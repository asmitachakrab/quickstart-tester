"""Stage 6: verification by ordinary code (brief 6.3, decision D4). No model output is trusted as evidence.

  1. the ORIGINAL replay script must fail at the same step with a matching error signature in two fresh sandboxes;
  2. the PATCHED replay script must pass that step in a fresh sandbox.
Only exit codes, captured output and file states count.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from qst.config import Config
from qst.models import FAILED, Confidence, FailureClass, ReplayScript, Run, RunMode, RunStatus, StepStatus
from qst.replay.runner import SandboxFactory, replay
from qst.replay.signature import same_failure


@dataclass
class VerifyResult:
    step_id: str
    original_runs: list[Run] = field(default_factory=list)
    patched_run: Run | None = None
    reproduced: bool = False        # failed twice with the same signature
    flaky: bool = False             # failed in one fresh run and passed in the other
    patched_passed: bool | None = None
    notes: list[str] = field(default_factory=list)


def _step(run: Run, step_id: str):
    return next((r for r in run.results if r.step_id == step_id), None)


def _usable(run: Run) -> bool:
    return run.status in (RunStatus.OK, RunStatus.PARTIAL)


def verify_original(script: ReplayScript, step_id: str, make_sandbox: SandboxFactory, cfg: Config, guide_urls=None,
                    known_first: Run | None = None) -> VerifyResult:
    """Run the original script in two fresh sandboxes (the first may be supplied from the earlier literal run)."""
    vr = VerifyResult(step_id=step_id)
    runs: list[Run] = [known_first] if known_first else []
    while len(runs) < 2:
        runs.append(replay(script, make_sandbox, cfg, RunMode.VERIFY_ORIGINAL, guide_urls))
    vr.original_runs = runs
    if not all(_usable(r) for r in runs):
        vr.notes.append("a verification run did not complete (env_failed or budget_exceeded); cannot confirm")
        return vr
    a, b = _step(runs[0], step_id), _step(runs[1], step_id)
    if a is None or b is None:
        vr.notes.append("step missing from a run")
        return vr
    fa, fb = a.status in FAILED, b.status in FAILED
    if fa and fb:
        vr.reproduced = same_failure(a.error_signature, b.error_signature)
        if not vr.reproduced:
            vr.notes.append("failed twice with different error signatures")
    elif fa != fb:
        vr.flaky = True
        vr.notes.append("failed in one fresh run and not in the other")
    return vr


def verify_patch(vr: VerifyResult, patched: ReplayScript, make_sandbox: SandboxFactory, cfg: Config, guide_urls=None) -> VerifyResult:
    run = replay(patched, make_sandbox, cfg, RunMode.VERIFY_PATCHED, guide_urls)
    vr.patched_run = run
    if not _usable(run):
        vr.patched_passed = None
        vr.notes.append("patched run did not complete")
        return vr
    # the target step, and every step before it, must not fail in the patched run
    order = [s.id for s in patched.steps]
    if vr.step_id in order:
        upto = set(order[: order.index(vr.step_id) + 1])
    else:
        upto = {vr.step_id}
    bad = [r.step_id for r in run.results if r.step_id in upto and r.status in FAILED]
    if run.results and any(r.step_id == "install" and r.status in FAILED for r in run.results):
        bad.append("install")
    tgt = _step(run, vr.step_id)
    vr.patched_passed = (not bad) and (tgt is None or tgt.status not in FAILED)
    if tgt is not None and tgt.status is StepStatus.NOT_TESTED:
        vr.patched_passed = None
        vr.notes.append("target step was not tested in the patched run")
    return vr


def assign_confidence(vr: VerifyResult, failure_class: FailureClass) -> Confidence:
    """Brief 6.4. Only Confirmed findings may ever be proposed for sending to a maintainer."""
    if failure_class in (FailureClass.ENV_FAULT, FailureClass.AGENT_FAULT, FailureClass.NEEDS_CREDENTIALS, FailureClass.FLAKY,
                         FailureClass.LIBRARY_BUG):
        return Confidence.NOT_A_GUIDE_FAULT
    if vr.flaky:
        return Confidence.NOT_A_GUIDE_FAULT
    if not vr.reproduced:
        return Confidence.SUSPECTED
    if failure_class is FailureClass.GUIDE_FAULT and vr.patched_passed:
        return Confidence.CONFIRMED
    return Confidence.REPRODUCED
