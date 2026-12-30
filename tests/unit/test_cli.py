from typer.testing import CliRunner

from qst.cli import app
from qst.models import Confidence, Finding, Guide
from qst.store import Store

r = CliRunner()


def test_help_lists_commands_and_report_works(tmp_path):
    out = r.invoke(app, ["--help"]).output
    assert all(c in out for c in ("run", "report", "review", "watch"))
    st = Store(tmp_path)
    st.put_guide(Guide(id="g", url="http://x", library="toy"))
    st.put_finding(Finding(id="f", guide_id="g", step_id="s1", confidence=Confidence.SUSPECTED, quote="q"))
    res = r.invoke(app, ["report", "g", "--home", str(tmp_path)])
    assert res.exit_code == 0 and "Suspected" in res.output


def test_review_refuses_to_approve_non_confirmed(tmp_path):
    st = Store(tmp_path)
    st.put_guide(Guide(id="g", url="http://x", library="toy"))
    st.put_finding(Finding(id="f", guide_id="g", step_id="s1", confidence=Confidence.REPRODUCED, quote="q"))
    res = r.invoke(app, ["review", "g", "--home", str(tmp_path), "--drafts", str(tmp_path / "d")], input="approve\n\n")
    assert "not allowed" in res.output and not list((tmp_path / "d").glob("*"))
