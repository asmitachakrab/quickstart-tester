from qst.agent.newcomer import mentioned_in_guide, run_agent
from qst.config import Config, Limits
from qst.llm.client import FakeClient, text_response, tool_response
from qst.models import ReplayScript, RunStatus, Step, StepKind, StepStatus
from qst.sandbox.base import CommandResult

SCRIPT = ReplayScript(guide_id="g", package="toy", install_cmd="pip install toy",
                      steps=[Step(id="s1", kind=StepKind.SHELL, content="toy --version"), Step(id="s2", kind=StepKind.PYTHON, content="import toy")])


class Sbx:
    image_digest = "fake"
    cmds: list = []

    def start(self, *a): pass
    def run(self, c, t, cwd=None):
        Sbx.cmds.append(c)
        return CommandResult(exit_code=1 if "boom" in c else 0, output="ModuleNotFoundError" if "boom" in c else "ok")
    def write_file(self, p, c): pass
    def read_file(self, p, m): return "x"
    def list_dir(self, p): return ["a"]
    def destroy(self): self.gone = True


def go(script_calls, cfg=None):
    Sbx.cmds = []
    return run_agent(SCRIPT, Sbx, FakeClient(script_calls), cfg or Config())


def test_followed_guide_has_no_deviation():
    run, devs = go([tool_response(("run_command", {"command": "pip install toy"})),
                    tool_response(("run_command", {"command": "toy --version"})), tool_response(("finish", {"outcome": "completed"}))])
    assert not devs and [r.status for r in run.results] == [StepStatus.PASS] * 2 and run.status is RunStatus.OK


def test_undeclared_command_is_recorded_declared_is_not_flagged():
    run, devs = go([tool_response(("run_command", {"command": "pip install numpy"})),
                    tool_response(("note_deviation", {"kind": "missing_dependency", "action": "pip install scipy", "reason": "guide import fails"})),
                    tool_response(("run_command", {"command": "pip install scipy"})), tool_response(("finish", {"outcome": "blocked"}))])
    assert [d.kind for d in devs] == ["undeclared", "missing_dependency"]


def test_failed_command_status_and_output_kept():
    run, _ = go([tool_response(("run_command", {"command": "boom"})), tool_response(("finish", {"outcome": "blocked"}))])
    assert run.results[0].status is StepStatus.FAIL and "ModuleNotFoundError" in run.results[0].output


def test_step_limit_ends_as_budget_exceeded_not_guide_fault():
    cfg = Config(limits=Limits(max_steps=3))
    run, _ = go(lambda r: tool_response(("list_dir", {"path": "."})), cfg) if False else run_agent(
        SCRIPT, Sbx, FakeClient(lambda r: tool_response(("list_dir", {"path": "."}))), cfg)
    assert run.status is RunStatus.BUDGET_EXCEEDED and "max_steps" in run.limits_hit


def test_injection_in_tool_output_is_wrapped_as_data():
    c = FakeClient([tool_response(("run_command", {"command": "toy --version"})), tool_response(("finish", {"outcome": "completed"}))])
    run_agent(SCRIPT, Sbx, c, Config())
    sent = c.calls[1].messages[-1]["content"][0]["content"]
    assert sent.startswith("<untrusted_data")


def test_agent_ending_without_finish_is_noted():
    run, _ = go([text_response("I am done")])
    assert any("without calling finish" in n for n in run.notes)


def test_mentioned_in_guide():
    assert mentioned_in_guide("pip install toy", SCRIPT) and mentioned_in_guide("toy --version", SCRIPT)
    assert not mentioned_in_guide("pip install numpy", SCRIPT)
