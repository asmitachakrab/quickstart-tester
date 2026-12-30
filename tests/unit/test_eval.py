from qst.eval.metrics import detection_scores, fmt_rate, wilson
from qst.eval.mutators import mutate_all, undefined_variable, wrong_import
from qst.models import ReplayScript, Step, StepKind

S = ReplayScript(guide_id="g", package="toy", install_cmd="pip install toy", steps=[
    Step(id="s1", kind=StepKind.PYTHON, content="import toy"),
    Step(id="s2", kind=StepKind.PYTHON, content="data = [1, 2]\ntoy.run(data)")])


def test_wilson_known_values():
    lo, hi = wilson(2, 20)
    assert 0.027 < lo < 0.03 and 0.30 < hi < 0.31          # matches the round-1 note: 2.8% to 30.1%
    assert wilson(0, 0) is None and fmt_rate(0, 0) == "<NO SCORED CASES>"


def test_unscored_rows_are_excluded_from_rates():
    rows = [{"status": "scored", "injected": True, "flagged_step_correct": True, "class_correct": True},
            {"status": "skipped", "injected": True, "flagged_step_correct": True},
            {"status": "inconclusive", "injected": False}]
    d = detection_scores(rows)
    assert d["scored"] == 1 and d["unscored"] == 2 and d["detected"].startswith("1 of 1")


def test_mutators_do_not_change_original_and_record_truth():
    n, truth = undefined_variable(S)
    assert "data = " not in n.steps[1].content and "data = " in S.steps[1].content and truth["step"] == "s2"
    n, truth = wrong_import(S)
    assert "toy_x" in n.steps[0].content
    assert set(mutate_all(S)) >= {"drop_install", "undefined_variable", "wrong_import", "pin_old_version", "reorder_steps"}
