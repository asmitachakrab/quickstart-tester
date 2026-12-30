"""Evaluation runner (brief 14). Compares the tool and the baselines on set P (injected faults, truth known) and set C (clean guides).

B0 literal replay: flags the first failing step, no explanation.  B1 read-only model: reads the guide and guesses, runs nothing.
B2 general agent: same sandbox and budget, no contract and no verification.  Every result file records the settings (principle 8).
Nothing here invents a number: with no scored cases the rate prints <NO SCORED CASES>."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from pydantic import BaseModel

from qst.agent.newcomer import guide_text, run_agent
from qst.classify.classifier import classify
from qst.config import Config
from qst.eval.metrics import detection_scores
from qst.llm.client import LLMClient, LLMRequest, StageError, complete_json
from qst.llm.prompts import DATA_RULE, PROMPT_VERSION
from qst.models import FAILED, ReplayScript, RunMode, now
from qst.replay.runner import SandboxFactory, replay

B2_SYSTEM = "You are a coding agent. Make the following guide's commands work in a clean sandbox and report which step is broken. " + DATA_RULE


class B1Out(BaseModel):
    broken_step: str | None = None
    failure_class: str | None = None


def first_failing(run) -> str | None:
    for r in run.results:
        if r.status in FAILED:
            return r.step_id
    return None


def eval_case_b0(script, truth, make_sandbox, cfg) -> dict:
    run = replay(script, make_sandbox, cfg, RunMode.LITERAL)
    if run.status.value not in ("ok", "partial"):
        return {"status": "inconclusive", "why": run.status.value}
    got = first_failing(run)
    if truth is None:
        return {"status": "scored", "injected": False, "flagged": got is not None, "flagged_step_correct": None if got is None else False}
    want = truth["step"]
    if want == "install":
        ok = any(r.step_id == "install" and r.status in FAILED for r in run.results) or got is not None
    else:
        ok = got == want
    return {"status": "scored", "injected": True, "flagged": got is not None, "flagged_step_correct": ok, "class_correct": None}


def eval_case_tool(script, truth, make_sandbox, client, cfg) -> dict:
    run = replay(script, make_sandbox, cfg, RunMode.LITERAL)
    if run.status.value not in ("ok", "partial"):
        return {"status": "inconclusive", "why": run.status.value}
    got = first_failing(run)
    res = next((r for r in run.results if r.step_id == got), None)
    cls = None
    if got and res:
        st = next((s for s in script.steps if s.id == got), None)
        if st:
            cls = classify(client, st, res)
    row = {"status": "scored", "injected": truth is not None, "flagged": got is not None}
    if truth is None:
        row["flagged_step_correct"] = None if got is None else False
    else:
        row["flagged_step_correct"] = got == truth["step"] or (truth["step"] == "install" and got is not None)
        row["class_correct"] = None if cls is None else (cls.failure_class.value == truth["class"] and (truth["sub_type"] == cls.sub_type))
    return row


def eval_case_b1(script, truth, client, cfg) -> dict:
    req = LLMRequest(stage="b1", system="Read this getting-started guide WITHOUT running it. Say which step id will fail, if any. " + DATA_RULE +
                     ' Reply JSON: {"broken_step": "<id or null>", "failure_class": "..."}',
                     messages=[{"role": "user", "content": guide_text(script)}])
    try:
        out = complete_json(client, req, B1Out)
    except StageError:
        return {"status": "inconclusive", "why": "unparseable"}
    row = {"status": "scored", "injected": truth is not None, "flagged": out.broken_step is not None}
    if truth is None:
        row["flagged_step_correct"] = None if out.broken_step is None else False
    else:
        row["flagged_step_correct"] = out.broken_step == truth["step"]
        row["class_correct"] = None
    return row


def eval_case_b2(script, truth, make_sandbox, client, cfg) -> dict:
    run, _ = run_agent(script, make_sandbox, client, cfg, mode=RunMode.BASELINE_B2, system=B2_SYSTEM, contract=False)
    if run.status.value not in ("ok", "partial"):
        return {"status": "inconclusive", "why": run.status.value}
    failed = any(r.status in FAILED for r in run.results)
    return {"status": "scored", "injected": truth is not None, "flagged": failed,
            "flagged_step_correct": (failed if truth is not None else (False if failed else None)), "class_correct": None}


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def run_eval(cases: list[tuple[str, ReplayScript, dict | None]], systems: list[str], make_sandbox: SandboxFactory, client: LLMClient | None,
             cfg: Config, dataset_version: str, out_path: Path | None = None) -> dict:
    """cases = [(case_id, script, truth or None for a clean guide)]. Per-case failures are isolated and counted."""
    table: dict[str, list[dict]] = {s: [] for s in systems}
    for cid, script, truth in cases:
        for s in systems:
            try:
                if s == "b0":
                    row = eval_case_b0(script, truth, make_sandbox, cfg)
                elif s == "tool":
                    row = eval_case_tool(script, truth, make_sandbox, client, cfg)
                elif s == "b1":
                    row = eval_case_b1(script, truth, client, cfg)
                elif s == "b2":
                    row = eval_case_b2(script, truth, make_sandbox, client, cfg)
                else:
                    row = {"status": "skipped", "why": "unknown system"}
            except Exception as e:  # noqa: BLE001 principle 6
                row = {"status": "inconclusive", "why": f"{type(e).__name__}: {e}"[:200]}
            table[s].append({"case": cid, **row})
    result = {"date": now(), "commit": git_commit(), "prompt_version": PROMPT_VERSION, "model": cfg.model or "<NOT SET>",
              "dataset_version": dataset_version, "settings": {"limits": cfg.limits.model_dump(), "image": cfg.sandbox_image},
              "systems": {s: {"rows": rows, "scores": detection_scores(rows)} for s, rows in table.items()}}
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result


def gate_report(result: dict, gate: str) -> str:
    """Report gates plainly (brief 0). Placeholders stay placeholders until a saved run exists."""
    return f"Gate {gate}: <PLACEHOLDER: threshold from brief section 14> vs measured: " + json.dumps(
        {s: v["scores"] for s, v in result["systems"].items()})
