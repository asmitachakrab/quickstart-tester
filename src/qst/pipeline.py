"""The pipeline (brief 8): a plain state machine over stages. Each stage saves its result, so a crashed run resumes (brief 17).

fetch -> extract -> literal replay -> (per failing step) reproduce -> classify -> diagnose/fix -> verify -> findings
One broken guide never stops a batch: errors are caught per guide and recorded."""
from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field

from qst.classify.classifier import classify
from qst.config import Config
from qst.diagnose.fixer import PatchRejected, apply_edits, check_sanity, make_diff, propose_fix
from qst.diagnose.lookups import get_release_history
from qst.extract.steps import CoverageError, build_script, compile_pages
from qst.fetch.fetcher import Fetcher, FetchError
from qst.guard import injection
from qst.guard.limits import Budget
from qst.llm.client import LLMClient
from qst.models import (
    FAILED,
    Confidence,
    FailureClass,
    Finding,
    Guide,
    Patch,
    ReplayScript,
    Run,
    RunMode,
    RunStatus,
)
from qst.replay.runner import SandboxFactory, replay
from qst.store import Store
from qst.trace.logger import Tracer
from qst.verify.verifier import assign_confidence, verify_original, verify_patch

MAX_FAILING_STEPS = 5
MAX_FIX_ATTEMPTS = 3


@dataclass
class GuideOutcome:
    guide_id: str
    status: str = "ok"                 # ok | fetch_failed | extract_failed | env_failed | error
    run: Run | None = None
    findings: list[Finding] = field(default_factory=list)
    error: str = ""


def guide_from_spec(spec: dict) -> Guide:
    p = spec["pages"][0]
    return Guide(id=spec["id"], url=p["url"], library=spec.get("library", spec["package"]), pip_name=spec["package"], format=p.get("format", "html"))


def prepare_script(spec: dict, fetcher: Fetcher, store: Store, cfg: Config) -> tuple[Guide, ReplayScript]:
    """Stages 1-2. Raises FetchError or CoverageError; the caller records the status."""
    guide = guide_from_spec(spec)
    pages, raw = [], []
    for p in spec["pages"]:
        page = fetcher.get(p["url"])
        raw.append(page.sha256)
        pages.append((page.text, p.get("format", "html"), p.get("section")))
    guide.content_hash = hashlib.sha256("".join(raw).encode()).hexdigest()
    steps, skipped = compile_pages(guide, pages, spec.get("hints"))
    inst_texts, inst_steps = [], []
    for u in spec.get("install_pages", []):
        t = fetcher.get(u).text
        inst_texts.append(t)
        try:
            s2, _ = compile_pages(guide, [(t, "html", None)], spec.get("hints"))
            inst_steps += s2
        except CoverageError:
            pass
    script = build_script(guide, spec["package"], steps, skipped, inst_texts, inst_steps, cfg.python_version,
                          spec.get("credential_markers"), spec.get("stop_at_credentials", False), (spec.get("hints") or {}).get("long_running"))
    store.put_guide(guide)
    store.put_script(script)
    return guide, script


def _quote(script: ReplayScript, step_id: str) -> str:
    st = next((s for s in script.steps if s.id == step_id), None)
    return f"{st.source_span}: {st.content}" if st else ""


def analyse_failures(script: ReplayScript, first_run: Run, make_sandbox: SandboxFactory, client: LLMClient, cfg: Config, store: Store,
                     tracer: Tracer, fetcher: Fetcher | None = None, guide_urls=None, budget: Budget | None = None) -> list[Finding]:
    """Stages 4-6 for the failing steps of one literal run."""
    out: list[Finding] = []
    failing = [r for r in first_run.results if r.status in FAILED][:MAX_FAILING_STEPS]
    for res in failing:
        step = next((s for s in script.steps if s.id == res.step_id), None)
        if step is None:       # install failures have no step: record, do not guess
            f = Finding(id=f"{script.guide_id}-{res.step_id}-{uuid.uuid4().hex[:6]}", guide_id=script.guide_id, step_id=res.step_id,
                        cause="install step failed", confidence=Confidence.SUSPECTED, original_run_ids=[first_run.id],
                        quote=script.install_cmd or "")
            store.put_finding(f)
            out.append(f)
            continue
        with tracer.stage(f"verify_original:{step.id}"):
            vr = verify_original(script, step.id, make_sandbox, cfg, guide_urls, known_first=first_run)
        for r in vr.original_runs:
            store.put_run(r)
        with tracer.stage(f"classify:{step.id}"):
            cl = classify(client, step, res, budget=budget, tracer=tracer)
        f = Finding(id=f"{script.guide_id}-{step.id}-{uuid.uuid4().hex[:6]}", guide_id=script.guide_id, step_id=step.id,
                    failure_class=cl.failure_class, sub_type=cl.sub_type, cause=cl.cause, evidence_refs=cl.evidence_quotes,
                    quote=_quote(script, step.id), original_run_ids=[r.id for r in vr.original_runs])
        if cl.failure_class is FailureClass.GUIDE_FAULT and vr.reproduced:
            notes = get_release_history(fetcher, script.package) if fetcher else ""
            prior: list[str] = []
            for attempt in range(1, MAX_FIX_ATTEMPTS + 1):
                try:
                    prop = propose_fix(client, script, step.id, res.output, cl.cause, notes, prior, budget, tracer)
                    check_sanity(script, step.id, prop)
                except PatchRejected as e:
                    tracer.guardrail("patch_rejected", reason=str(e), attempt=attempt)
                    prior.append(f"attempt {attempt} rejected before running: {e}")
                    continue
                patched = apply_edits(script, prop)
                with tracer.stage(f"verify_patch:{step.id}"):
                    verify_patch(vr, patched, make_sandbox, cfg, guide_urls)
                if vr.patched_run:
                    store.put_run(vr.patched_run)
                p = Patch(id=f"{f.id}-p{attempt}", finding_id=f.id, suggested_text=prop.suggested_text,
                          diff=make_diff(step.content, prop.suggested_text or step.content, step.source_span), attempt_number=attempt,
                          verify_run_id=vr.patched_run.id if vr.patched_run else None, verified=bool(vr.patched_passed))
                store.put_patch(p)
                if vr.patched_passed:
                    f.patch_id, f.patched_run_id = p.id, p.verify_run_id
                    break
                prior.append(f"attempt {attempt} did not pass verification: {prop.explanation[:200]}")
        f.confidence = assign_confidence(vr, f.failure_class)
        store.put_finding(f)
        out.append(f)
    return out


def run_guide(spec: dict, cfg: Config, store: Store, client: LLMClient, make_sandbox: SandboxFactory, fetcher: Fetcher,
              analyse: bool = True) -> GuideOutcome:
    gid = spec["id"]
    oc = GuideOutcome(gid)
    run_id = f"pipe-{gid}-{uuid.uuid4().hex[:6]}"
    tracer = Tracer(store, run_id)
    try:
        with tracer.stage("extract"):
            _, script = prepare_script(spec, fetcher, store, cfg)
            store.checkpoint(run_id, "script", {"digest": script.digest()})
    except FetchError as e:
        oc.status, oc.error = "fetch_failed", str(e)
        return oc
    except CoverageError as e:
        oc.status, oc.error = "extract_failed", str(e)
        return oc
    except Exception as e:  # noqa: BLE001 per-guide isolation (principle 6)
        oc.status, oc.error = "error", f"{type(e).__name__}: {e}"
        return oc
    for t in (s.content for s in script.steps):
        if injection.scan(t):
            tracer.guardrail("injection_scan", source="guide_step", guide=gid)
            break
    try:
        guide_urls = [p["url"] for p in spec["pages"]] + spec.get("install_pages", [])
        with tracer.stage("literal_replay"):
            run = replay(script, make_sandbox, cfg, RunMode.LITERAL, guide_urls)
        store.put_run(run)
        oc.run = run
        if run.status is RunStatus.ENV_FAILED:
            oc.status = "env_failed"
            return oc
        if analyse:
            oc.findings = analyse_failures(script, run, make_sandbox, client, cfg, store, tracer, fetcher, guide_urls, Budget(cfg.limits, cfg))
    except Exception as e:  # noqa: BLE001 per-guide isolation (principle 6)
        oc.status, oc.error = "error", f"{type(e).__name__}: {e}"
    return oc


def run_batch(specs: list[dict], cfg: Config, store: Store, client: LLMClient, make_sandbox: SandboxFactory, fetcher: Fetcher,
              analyse: bool = True) -> list[GuideOutcome]:
    return [run_guide(s, cfg, store, client, make_sandbox, fetcher, analyse) for s in specs]


def summary_counts(outcomes: list[GuideOutcome]) -> dict:
    """Counts as 'x of N' over guides that were actually scored (principle 1)."""
    scored = [o for o in outcomes if o.status == "ok" and o.run is not None]
    confirmed = sum(1 for o in scored if any(f.confidence is Confidence.CONFIRMED for f in o.findings))
    repro = sum(1 for o in scored if any(f.confidence in (Confidence.CONFIRMED, Confidence.REPRODUCED) for f in o.findings))
    return {"guides_total": len(outcomes), "guides_scored": len(scored), "not_scored": len(outcomes) - len(scored),
            "with_confirmed_finding": confirmed, "with_reproduced_or_confirmed": repro}
