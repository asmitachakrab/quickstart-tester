import json
import re

from qst.demo import main as demo_main
from qst.models import Finding
from qst.site.build import build
from qst.store import Store


def data_of(html: str) -> dict:
    return json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.DOTALL).group(1))


def test_site_builds_with_real_m0_counts_and_honest_status(tmp_path):
    out = build(__import__("pathlib").Path("."), tmp_path / "s")
    d = data_of(out.read_text(encoding="utf-8"))
    assert len(d["guides"]) == 20 and d["cards"][0]["value"] == "2 of 20" and d["cards"][2]["value"] == "12 of 20" and "NOT passed" in d["m0_note"]
    assert "has not been run against real guides" in d["status"] and d["findings"] == []


def test_demo_site_is_labelled_demo_and_has_a_confirmed_finding(tmp_path):
    home = demo_main(str(tmp_path / "h"))
    out = build(__import__("pathlib").Path("."), tmp_path / "s", Store(home), ["toylib-demo"], demo=True)
    d = data_of(out.read_text(encoding="utf-8"))
    assert d["status"].startswith("DEMO DATA") and d["findings"][0]["confidence"] == "confirmed"


def test_hostile_text_cannot_break_out_of_the_page(tmp_path):
    st = Store(tmp_path / "h")
    st.put_finding(Finding(id="x", guide_id="g", step_id="s", quote="</script><script>alert(1)</script>", cause="<img src=x onerror=alert(1)>"))
    html = build(__import__("pathlib").Path("."), tmp_path / "s", st, ["g"]).read_text(encoding="utf-8")
    assert html.count("</script>") == html.count("<script")                     # no injected closing tag
    assert data_of(html)["findings"][0]["quote"].startswith("</script>")        # data survives intact
    assert ".innerHTML" not in html and "insertAdjacentHTML" not in html and "document.write" not in html
