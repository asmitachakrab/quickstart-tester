import json

from qst.config import Config
from qst.eval.mutators import undefined_variable
from qst.eval.runner import eval_case_b0, eval_case_b1, eval_case_tool, run_eval
from qst.llm.client import FakeClient, text_response
from qst.models import ReplayScript, Step, StepKind
from qst.sandbox.base import CommandResult

S = ReplayScript(guide_id="g", package="toy", install_cmd="pip install toy", steps=[
    Step(id="s1", kind=StepKind.PYTHON, content="import toy"),
    Step(id="s2", kind=StepKind.PYTHON, content="data = [1]\ntoy.run(data)")])


class Sbx:
    image_digest = "fake"
    def __init__(self): self.f = {}
    def start(self, *a): pass
    def run(self, c, t, cwd=None):
        sc = json.loads(self.f["script.json"])
        steps = []
        for s in sc["steps"]:
            bad = "toy.run(data)" in s["content"] and "data = " not in s["content"]
            steps.append({"step_id": s["id"], "status": "fail" if bad else "pass", "output": "NameError: name 'data' is not defined" if bad else "",
                          "error_signature": "x" if bad else None})
        self.f["result.json"] = json.dumps({"steps": steps, "python": "3.12", "pip_freeze": []})
        return CommandResult(exit_code=0)
    def write_file(self, p, c): self.f[p] = c
    def read_file(self, p, m): return self.f[p]
    def list_dir(self, p): return []
    def destroy(self): pass


CLS = text_response('{"failure_class":"GUIDE_FAULT","sub_type":"undefined_variable","cause":"c","evidence_quotes":["NameError: name \'data\' is not defined"]}')


def test_b0_and_tool_on_injected_and_clean():
    mutated, truth = undefined_variable(S)
    cfg = Config()
    assert eval_case_b0(mutated, truth, Sbx, cfg)["flagged_step_correct"] is True
    assert eval_case_b0(S, None, Sbx, cfg)["flagged"] is False
    r = eval_case_tool(mutated, truth, Sbx, FakeClient([CLS]), cfg)
    assert r["flagged_step_correct"] and r["class_correct"]


def test_b1_unparseable_is_inconclusive_not_a_miss_or_pass():
    r = eval_case_b1(S, {"step": "s2"}, FakeClient([text_response("x"), text_response("y")]), Config())
    assert r["status"] == "inconclusive"


def test_run_eval_records_settings_and_isolates_failures(tmp_path):
    mutated, truth = undefined_variable(S)
    res = run_eval([("p1", mutated, truth), ("c1", S, None)], ["b0", "tool", "nonsense"], Sbx, FakeClient(lambda r: CLS), Config(), "toy-v0", tmp_path / "r.json")
    assert res["dataset_version"] == "toy-v0" and res["prompt_version"] and res["model"] == "<NOT SET>"
    assert res["systems"]["nonsense"]["scores"]["scored"] == 0
    assert res["systems"]["b0"]["scores"]["detected"].startswith("1 of 1")
    assert (tmp_path / "r.json").exists()
