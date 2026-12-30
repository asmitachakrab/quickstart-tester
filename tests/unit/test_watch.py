from qst.models import Run, StepResult, StepStatus
from qst.watch.watcher import render_digest, update_state


def run(**st):
    return Run(id="r", guide_id="g", library_version="1.0", results=[StepResult(step_id=k, status=StepStatus(v)) for k, v in st.items()])


def test_first_run_is_baseline_then_regression_detected(tmp_path):
    p = tmp_path / "state.json"
    assert "baseline" in update_state(p, "g", "h1", run(s1="pass", s2="pass"))[0]
    assert update_state(p, "g", "h1", run(s1="pass", s2="pass")) == []
    ch = update_state(p, "g", "h1", run(s1="pass", s2="fail"))
    assert ch == ["step s2 now FAILS (was pass)"]
    assert "guide text changed" in update_state(p, "g", "h2", run(s1="pass", s2="fail"))


def test_digest_hides_baselines_and_says_when_nothing_changed():
    assert "Nothing changed" in render_digest({"g": ["baseline recorded (first run for this guide)"]})
    assert "now FAILS" in render_digest({"g": ["step s2 now FAILS (was pass)"]})
