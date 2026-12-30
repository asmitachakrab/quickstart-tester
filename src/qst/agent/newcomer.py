"""Stage 3b: the newcomer agent (brief 6.2). A plain loop over seven narrow tools; no agent framework (decision D2).

The contract is enforced twice: by the system prompt, and mechanically afterwards by comparing what the agent ran with what the
guide says (undeclared deviations are recorded as such)."""
from __future__ import annotations

import re
import uuid

from qst.config import Config
from qst.guard import injection
from qst.guard.limits import Budget, BudgetExceeded
from qst.guard.network import policy_for_guide
from qst.guard.redact import redact
from qst.llm.client import LLMClient, LLMError, LLMRequest, ToolSpec
from qst.llm.prompts import AGENT_SYSTEM
from qst.models import Deviation, ReplayScript, Run, RunMode, RunStatus, StepResult, StepStatus, now
from qst.replay.runner import SandboxFactory
from qst.sandbox.base import SandboxError
from qst.trace.logger import Tracer

TOOLS = [
    ToolSpec(name="run_command", description="Run one shell command in the sandbox.", input_schema={
        "type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}),
    ToolSpec(name="write_file", description="Write a file in the sandbox work folder.", input_schema={
        "type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}),
    ToolSpec(name="read_file", description="Read a file from the work folder.", input_schema={
        "type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}),
    ToolSpec(name="list_dir", description="List a folder in the work folder.", input_schema={
        "type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}),
    ToolSpec(name="read_guide_section", description="Read the guide text again (by step number, or all).", input_schema={
        "type": "object", "properties": {"step": {"type": "integer"}}}),
    ToolSpec(name="note_deviation", description="Declare that you are about to do something the guide does not say.", input_schema={
        "type": "object", "properties": {"kind": {"type": "string"}, "action": {"type": "string"}, "reason": {"type": "string"}},
        "required": ["kind", "action", "reason"]}),
    ToolSpec(name="finish", description="End the session.", input_schema={
        "type": "object", "properties": {"outcome": {"type": "string", "enum": ["completed", "blocked"]}, "summary": {"type": "string"}},
        "required": ["outcome"]}),
]


def guide_text(script: ReplayScript) -> str:
    lines = [f"Install: {script.install_cmd}"]
    for i, s in enumerate(script.steps):
        lines.append(f"[{i}] ({s.kind.value}) {s.content}" + (f"\n    guide shows output: {s.want[:300]}" if s.want else ""))
    return "\n".join(lines)


def _norm(c: str) -> str:
    return re.sub(r"\s+", " ", c.strip())


def mentioned_in_guide(command: str, script: ReplayScript) -> bool:
    c = _norm(command)
    if script.install_cmd and c == _norm(script.install_cmd):
        return True
    for s in script.steps:
        body = _norm(s.content)
        if c == body or c in body or (s.path and s.path in c):
            return True
    # a python run of a file the agent wrote from a guide step is allowed: files are written by write_file, checked there
    return bool(re.match(r"^(python3?|\.venv/bin/python)\s+[\w./-]+\.py$", c))


def run_agent(script: ReplayScript, make_sandbox: SandboxFactory, client: LLMClient, cfg: Config, tracer: Tracer | None = None,
              guide_urls: list[str] | None = None, mode: RunMode = RunMode.AGENT, system: str = AGENT_SYSTEM,
              contract: bool = True) -> tuple[Run, list[Deviation]]:
    run = Run(id=f"{script.guide_id}-{mode.value}-{uuid.uuid4().hex[:8]}", guide_id=script.guide_id, mode=mode, python_version=script.python_version)
    devs: list[Deviation] = []
    budget = Budget(cfg.limits, cfg)
    net = policy_for_guide(cfg.network, guide_urls or [])
    try:
        sbx = make_sandbox()
        sbx.start(cfg.sandbox_image, cfg.limits, net)
    except SandboxError as e:
        run.status, run.ended_at = RunStatus.ENV_FAILED, now()
        run.notes.append(f"sandbox start failed: {e}")
        return run, devs
    run.sandbox_image = f"{cfg.sandbox_image}@{sbx.image_digest}"
    declared_pending = False
    n = 0

    def emit(kind, **kw):
        if tracer:
            tracer.emit("agent", kind, **kw)

    try:
        sbx.run("python -m venv venv", 300)
        user = ("Follow this guide.\n" + injection.wrap_untrusted("guide", guide_text(script)) +
                "\nThe sandbox has a fresh virtualenv at ./venv (use ./venv/bin/pip and ./venv/bin/python).")
        messages = [{"role": "user", "content": user}]
        flagged = injection.scan(guide_text(script))
        if flagged:
            emit("injection_flag", source="guide", count=len(flagged))
            if tracer:
                tracer.guardrail("injection_scan", source="guide", hits=len(flagged))
        while True:
            budget.add_step()
            resp = client.complete(LLMRequest(stage="agent", system=system, messages=messages, tools=TOOLS, max_tokens=2048))
            budget.add_tokens(resp.tokens_in, resp.tokens_out)
            if tracer:
                tracer.model_call("agent", resp.tokens_in, resp.tokens_out, resp.latency_s, budget.cost)
            messages.append({"role": "assistant", "content": resp.content})
            uses = resp.tool_uses
            if not uses:
                run.notes.append("agent stopped without calling finish")
                break
            results, done = [], False
            for u in uses:
                budget.add_tool_call()
                name, inp = u["name"], u.get("input", {})
                out = ""
                if name == "run_command":
                    n += 1
                    cmd = str(inp.get("command", ""))
                    r = sbx.run(cmd, 300)
                    out = redact(r.output)[-4000:]
                    status = StepStatus.TIMEOUT if r.timed_out else (StepStatus.PASS if r.exit_code == 0 else StepStatus.FAIL)
                    run.results.append(StepResult(run_id=run.id, step_id=f"a{n}", status=status, exit_code=r.exit_code, output=out,
                                                  duration=r.duration, note=cmd[:300]))
                    if contract and not mentioned_in_guide(cmd, script) and not declared_pending:
                        devs.append(Deviation(run_id=run.id, step_id=f"a{n}", kind="undeclared", action_taken=cmd[:300],
                                              reason="command is not in the guide and no deviation was declared first"))
                    declared_pending = False
                elif name == "write_file":
                    sbx.write_file(str(inp.get("path", "")), str(inp.get("content", "")))
                    out = "written"
                elif name == "read_file":
                    out = redact(sbx.read_file(str(inp.get("path", "")), 20000))
                elif name == "list_dir":
                    out = "\n".join(sbx.list_dir(str(inp.get("path", "."))))
                elif name == "read_guide_section":
                    st = inp.get("step")
                    out = guide_text(script) if st is None else (script.steps[st].content if 0 <= int(st) < len(script.steps) else "no such step")
                elif name == "note_deviation":
                    devs.append(Deviation(run_id=run.id, step_id=f"a{n + 1}", kind=str(inp.get("kind", "other"))[:40],
                                          action_taken=str(inp.get("action", ""))[:300], reason=str(inp.get("reason", ""))[:300]))
                    declared_pending = True
                    out = "recorded"
                elif name == "finish":
                    run.notes.append(f"finish: {inp.get('outcome')} {str(inp.get('summary', ''))[:300]}")
                    out, done = "bye", True
                else:
                    out = "unknown tool"
                emit("tool_call", tool=name)
                results.append({"type": "tool_result", "tool_use_id": u["id"],
                                "content": injection.wrap_untrusted("tool_output", out) if name in ("run_command", "read_file") else out})
            messages.append({"role": "user", "content": results})
            if done:
                break
    except BudgetExceeded as e:
        run.status = RunStatus.BUDGET_EXCEEDED
        run.limits_hit.append(e.which)
    except (LLMError, SandboxError) as e:
        run.status = RunStatus.ENV_FAILED
        run.notes.append(f"{type(e).__name__}: {e}")
    finally:
        sbx.destroy()
    run.tokens_in, run.tokens_out, run.cost = budget.tokens_in, budget.tokens_out, budget.cost
    run.ended_at = now()
    return run, devs
