"""Literal replay (stage 3a and the verifier's engine): ship the driver and script into a fresh sandbox, read the result."""
from __future__ import annotations

import json
import uuid
from collections.abc import Callable
from importlib import resources

from qst.config import Config
from qst.guard.network import policy_for_guide
from qst.guard.redact import redact
from qst.models import ReplayScript, Run, RunMode, RunStatus, StepResult, StepStatus, now
from qst.sandbox.base import Sandbox, SandboxError

SandboxFactory = Callable[[], Sandbox]


def driver_source() -> str:
    return resources.files("qst.replay").joinpath("session_driver.py").read_text(encoding="utf-8")


def replay(script: ReplayScript, make_sandbox: SandboxFactory, cfg: Config, mode: RunMode = RunMode.LITERAL,
           guide_urls: list[str] | None = None, total_timeout_s: int = 3600) -> Run:
    """Run one script in one fresh sandbox. A sandbox that cannot start is retried once, then the run is env_failed."""
    run = Run(id=f"{script.guide_id}-{mode.value}-{uuid.uuid4().hex[:8]}", guide_id=script.guide_id, mode=mode,
              python_version=script.python_version)
    net = policy_for_guide(cfg.network, guide_urls or [])
    sbx: Sandbox | None = None
    for attempt in (1, 2):
        try:
            sbx = make_sandbox()
            sbx.start(cfg.sandbox_image, cfg.limits, net)
            break
        except SandboxError as e:
            run.notes.append(f"sandbox start failed (attempt {attempt}): {e}")
            sbx = None
    if sbx is None:
        run.status, run.ended_at = RunStatus.ENV_FAILED, now()
        return run
    try:
        run.sandbox_image = f"{cfg.sandbox_image}@{sbx.image_digest}"
        sbx.write_file("session_driver.py", driver_source())
        sbx.write_file("script.json", script.model_dump_json())
        res = sbx.run("python session_driver.py script.json result.json", total_timeout_s)
        if res.timed_out:
            run.status = RunStatus.BUDGET_EXCEEDED
            run.limits_hit.append("max_wall_seconds")
            run.notes.append("whole-session timeout; partial")
            return _finish(run)
        try:
            data = json.loads(sbx.read_file("result.json", cfg.limits.max_output_bytes * 20))
        except (SandboxError, json.JSONDecodeError, OSError):
            run.status = RunStatus.ENV_FAILED
            run.notes.append("no result.json from the session driver: " + redact(res.output[-500:]))
            return _finish(run)
        for s in data["steps"]:
            run.results.append(StepResult(run_id=run.id, step_id=s["step_id"], status=StepStatus(s["status"]), exit_code=s.get("exit_code"),
                                          output=s.get("output", "") or "", duration=s.get("duration", 0.0) or 0.0,
                                          error_signature=s.get("error_signature"), note=s.get("note")))
        for line in data.get("pip_freeze", []):
            if line.lower().startswith(script.package.lower().replace("-", "_") + "==") or line.lower().startswith(script.package.lower() + "=="):
                run.library_version = line.split("==", 1)[1]
        run.python_version = data.get("python", run.python_version)
        return _finish(run)
    finally:
        sbx.destroy()


def _finish(run: Run) -> Run:
    run.ended_at = now()
    return run
