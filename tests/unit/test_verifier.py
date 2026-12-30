"""Verifier tests use a scripted fake sandbox that returns canned session results: no real process, fully deterministic."""
import json

from qst.config import Config
from qst.models import Confidence, FailureClass, ReplayScript, Step, StepKind
from qst.sandbox.base import CommandResult
from qst.verify.verifier import assign_confidence, verify_original, verify_patch


class FakeSandbox:
    image_digest = "fake"
    plan: list = []          # list of result.json dicts, consumed in order across sandboxes

    def __init__(self):
        self.files = {}

    def start(self, image, limits, network): pass
    def run(self, command, timeout_s, cwd=None):
        self.files["result.json"] = json.dumps(FakeSandbox.plan.pop(0))
        return CommandResult(exit_code=0)
    def write_file(self, path, content): self.files[path] = content
    def read_file(self, path, max_bytes): return self.files[path]
    def list_dir(self, path): return list(self.files)
    def destroy(self): pass


def res(step_statuses):
    return {"python": "3.12.1", "steps": [{"step_id": sid, "status": st, "error_signature": sig} for sid, st, sig in step_statuses],
            "pip_freeze": ["toylib==1.0.0"]}


SCRIPT = ReplayScript(guide_id="g", package="toylib", steps=[Step(id="s1", kind=StepKind.PYTHON, content="a"), Step(id="s2", kind=StepKind.PYTHON, content="b")])
FAIL = res([("s1", "pass", None), ("s2", "fail", "s2|NameError|name 'x' is not defined")])
OK = res([("s1", "pass", None), ("s2", "pass", None)])
cfg = Config()


def run_plan(plan, patched=None):
    FakeSandbox.plan = list(plan)
    vr = verify_original(SCRIPT, "s2", FakeSandbox, cfg)
    if patched:
        verify_patch(vr, SCRIPT, FakeSandbox, cfg)
    return vr


def test_confirmed_when_fails_twice_same_signature_and_patch_passes():
    vr = run_plan([FAIL, FAIL, OK], patched=True)
    assert vr.reproduced and vr.patched_passed
    assert assign_confidence(vr, FailureClass.GUIDE_FAULT) is Confidence.CONFIRMED


def test_reproduced_when_no_fix_passes():
    vr = run_plan([FAIL, FAIL, FAIL], patched=True)
    assert vr.reproduced and vr.patched_passed is False
    assert assign_confidence(vr, FailureClass.GUIDE_FAULT) is Confidence.REPRODUCED


def test_suspected_when_signatures_differ():
    other = res([("s1", "pass", None), ("s2", "fail", "s2|KeyError|'a'")])
    vr = run_plan([FAIL, other])
    assert not vr.reproduced and not vr.flaky
    assert assign_confidence(vr, FailureClass.GUIDE_FAULT) is Confidence.SUSPECTED


def test_flaky_when_fail_once_pass_once_never_confirmed():
    vr = run_plan([FAIL, OK], patched=False)
    assert vr.flaky
    assert assign_confidence(vr, FailureClass.GUIDE_FAULT) is Confidence.NOT_A_GUIDE_FAULT


def test_non_guide_classes_are_never_confirmed():
    vr = run_plan([FAIL, FAIL, OK], patched=True)
    for c in (FailureClass.ENV_FAULT, FailureClass.LIBRARY_BUG, FailureClass.NEEDS_CREDENTIALS, FailureClass.AGENT_FAULT):
        assert assign_confidence(vr, c) is Confidence.NOT_A_GUIDE_FAULT
    assert assign_confidence(vr, FailureClass.UNSURE) is Confidence.REPRODUCED  # UNSURE is capped below Confirmed


def test_known_first_run_is_reused_and_incomplete_runs_block_confirmation():
    FakeSandbox.plan = [FAIL]
    first = __import__("qst.replay.runner", fromlist=["replay"]).replay(SCRIPT, FakeSandbox, cfg)
    FakeSandbox.plan = [FAIL]
    vr = verify_original(SCRIPT, "s2", FakeSandbox, cfg, known_first=first)
    assert vr.reproduced and len(vr.original_runs) == 2

    class Dead(FakeSandbox):
        def start(self, image, limits, network):
            from qst.sandbox.base import SandboxError
            raise SandboxError("no docker")
    vr2 = verify_original(SCRIPT, "s2", Dead, cfg)
    assert not vr2.reproduced and vr2.notes
    assert assign_confidence(vr2, FailureClass.GUIDE_FAULT) is Confidence.SUSPECTED


def test_patched_run_failing_an_earlier_step_is_not_a_pass():
    bad = res([("s1", "fail", "s1|X|y"), ("s2", "pass", None)])
    vr = run_plan([FAIL, FAIL, bad], patched=True)
    assert vr.patched_passed is False
