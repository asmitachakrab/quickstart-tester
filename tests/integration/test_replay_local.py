import sys

from qst.config import Config
from qst.extract.steps import build_script, compile_pages
from qst.models import Guide, RunMode, RunStatus, StepStatus
from qst.replay import runner
from qst.sandbox.local import LocalSandbox


def test_replay_end_to_end_with_local_sandbox_python_steps_only():
    """A real run of the session driver in a temp dir: install is a no-op python command, steps are literal."""
    g = Guide(id="toy", url="x", library="toylib")
    html = ("<pre>&gt;&gt;&gt; x = 2 + 2\n&gt;&gt;&gt; x\n4</pre><pre>&gt;&gt;&gt; x\n5</pre><pre>undefined_name_here</pre>"
            "<pre>&gt;&gt;&gt; 1/0\nTraceback (most recent call last):\nZeroDivisionError: division by zero</pre>")
    steps, sk = compile_pages(g, [(html, "html", None)])
    script = build_script(g, "toylib", steps, sk, [])
    script.install_cmd = f'"{sys.executable}" -c "print(1)"'
    run = runner.replay(script, lambda: LocalSandbox(allow_unsafe=True), Config(), RunMode.LITERAL)
    assert run.status is RunStatus.OK, run.notes
    st = {r.step_id: r for r in run.results}
    assert st["install"].status is StepStatus.PASS
    assert st["g0#0"].status is StepStatus.PASS and st["g0#1"].status is StepStatus.PASS        # x = 4 matches
    assert st["g0#2"].status is StepStatus.OUTPUT_MISMATCH                                      # shows 5, gets 4
    assert st["g0#3"].status is StepStatus.FAIL and "NameError" in st["g0#3"].error_signature
    assert st["g0#4"].status is StepStatus.PASS and st["g0#4"].note == "expected_exception_shown_in_guide"
