import json

import pytest

from qst.config import Config
from qst.fetch.fetcher import Fetcher
from qst.llm.client import FakeClient, text_response
from qst.models import Confidence, FailureClass
from qst.pipeline import run_guide, summary_counts
from qst.report.render import guide_report_json, guide_report_md
from qst.review.queue import ReviewError, decide, write_drafts
from qst.sandbox.base import CommandResult
from qst.store import Store

PAGE = """<html><body><pre>pip install toy</pre><pre>import toy
toy.run(data)</pre></body></html>"""
SPEC = {"id": "toyg", "package": "toy", "pages": [{"url": "https://example.test/guide", "format": "html"}]}


class Sbx:
    """Fake sandbox. Results depend on whether the script it was given contains 'data = ' (i.e. the patch)."""
    image_digest = "fake"

    def __init__(self): self.f = {}
    def start(self, *a): pass
    def run(self, c, t, cwd=None):
        script = json.loads(self.f["script.json"])
        patched = any("data = " in s["content"] for s in script["steps"])
        steps = []
        for s in script["steps"]:
            bad = "toy.run(data)" in s["content"] and not patched
            steps.append({"step_id": s["id"], "status": "fail" if bad else "pass",
                          "output": "NameError: name 'data' is not defined" if bad else "",
                          "error_signature": f"{s['id']}|NameError|name 'data' is not defined" if bad else None})
        self.f["result.json"] = json.dumps({"python": "3.12", "steps": steps, "pip_freeze": ["toy==1.0"]})
        return CommandResult(exit_code=0)
    def write_file(self, p, c): self.f[p] = c
    def read_file(self, p, m): return self.f[p]
    def list_dir(self, p): return []
    def destroy(self): pass


def fetcher(): return Fetcher(opener=lambda url, *a, **k: PAGE.encode() if "guide" in url else b"", min_interval_s=0)


CLS = text_response('{"failure_class":"GUIDE_FAULT","sub_type":"undefined_variable","cause":"data never defined","evidence_quotes":["NameError: name \'data\' is not defined"]}')
FIX = text_response('{"edits":[{"op":"insert_before","step_id":"%s","kind":"python","content":"data = [1, 2]"}],"suggested_text":"data = [1, 2]\\ntoy.run(data)","explanation":"define data"}')


def test_full_pipeline_confirms_and_review_gates_drafts(tmp_path):
    store = Store(tmp_path)
    probe = run_guide(SPEC, Config(), store, FakeClient([]), Sbx, fetcher(), analyse=False)   # find the failing step id
    sid = probe.run.results[-1].step_id
    store2 = Store(tmp_path / "b")
    client = FakeClient([CLS, text_response(FIX.content[0]["text"] % sid)])
    oc = run_guide(SPEC, Config(), store2, client, Sbx, fetcher())
    assert oc.status == "ok" and len(oc.findings) == 1
    f = oc.findings[0]
    assert f.failure_class is FailureClass.GUIDE_FAULT and f.confidence is Confidence.CONFIRMED and f.patch_id
    assert summary_counts([oc])["with_confirmed_finding"] == 1
    assert "Confirmed" in guide_report_md(store2, "toyg") and json.loads(guide_report_json(store2, "toyg"))["findings"]
    assert write_drafts(store2, "toyg", tmp_path / "d", cap=3) == []          # not reviewed yet: no draft
    decide(store2, f.id, "approved", "looks right")
    paths = write_drafts(store2, "toyg", tmp_path / "d", cap=3)
    assert len(paths) == 1 and "not been posted anywhere" in paths[0].read_text(encoding="utf-8")


def test_unsure_class_never_becomes_confirmed_or_draftable(tmp_path):
    store = Store(tmp_path)
    client = FakeClient([text_response('{"failure_class":"UNSURE","cause":"?","evidence_quotes":[]}')])
    oc = run_guide(SPEC, Config(), store, client, Sbx, fetcher())
    f = oc.findings[0]
    assert f.confidence is Confidence.REPRODUCED
    with pytest.raises(ReviewError):
        decide(store, f.id, "approved")


def test_fetch_failure_is_isolated_and_not_scored(tmp_path):
    def bad(url, *a, **k): raise OSError("boom")
    oc = run_guide(SPEC, Config(), Store(tmp_path), FakeClient([]), Sbx, Fetcher(opener=bad, min_interval_s=0, sleep=lambda s: None), analyse=False)
    assert oc.status == "fetch_failed"
    assert summary_counts([oc])["guides_scored"] == 0 and summary_counts([oc])["not_scored"] == 1
