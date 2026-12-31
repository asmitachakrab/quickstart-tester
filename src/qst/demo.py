"""Offline demo: runs the whole pipeline on a made-up guide with a FAKE sandbox and a FAKE model, then writes a report and a results page.

Nothing is downloaded, installed or executed on your machine, and no model is called. It shows what the outputs look like. It is NOT a
measurement of anything: the 'failures' below are scripted."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from qst.config import Config
from qst.fetch.fetcher import Fetcher
from qst.llm.client import FakeClient, text_response
from qst.pipeline import run_guide
from qst.report.render import guide_report_md, results_page_html
from qst.sandbox.base import CommandResult
from qst.store import Store

PAGE = b"<html><body><pre>pip install toylib</pre><pre>import toylib\ntoylib.run(data)</pre></body></html>"
SPEC = {"id": "toylib-demo", "package": "toylib", "pages": [{"url": "https://example.test/guide", "format": "html"}]}


class _FakeSandbox:
    image_digest = "fake-demo"

    def __init__(self):
        self.f = {}

    def start(self, *a):
        pass

    def run(self, c, t, cwd=None):
        sc = json.loads(self.f["script.json"])
        fixed = any("data = " in s["content"] for s in sc["steps"])
        steps = []
        for s in sc["steps"]:
            bad = "toylib.run(data)" in s["content"] and not fixed
            steps.append({"step_id": s["id"], "status": "fail" if bad else "pass",
                          "output": "NameError: name 'data' is not defined" if bad else "",
                          "error_signature": f"{s['id']}|NameError|name 'data' is not defined" if bad else None})
        self.f["result.json"] = json.dumps({"python": "3.12", "steps": steps, "pip_freeze": ["toylib==1.0"]})
        return CommandResult(exit_code=0)

    def write_file(self, p, c):
        self.f[p] = c

    def read_file(self, p, m):
        return self.f[p]

    def list_dir(self, p):
        return []

    def destroy(self):
        pass


def main(out_dir: str | None = None) -> Path:
    out = Path(out_dir or tempfile.mkdtemp(prefix="qst-demo-"))
    store = Store(out)
    fetcher = Fetcher(opener=lambda url, *a, **k: PAGE if "guide" in url else b"", min_interval_s=0)
    probe = run_guide(SPEC, Config(home=out), Store(out / "probe"), FakeClient([]), _FakeSandbox, fetcher, analyse=False)
    sid = probe.run.results[-1].step_id
    cls = text_response('{"failure_class":"GUIDE_FAULT","sub_type":"undefined_variable","cause":"the guide uses `data` but never defines it",'
                        '"evidence_quotes":["NameError: name \'data\' is not defined"]}')
    fix = text_response(json.dumps({"edits": [{"op": "insert_before", "step_id": sid, "kind": "python", "content": "data = [1, 2, 3]"}],
                                    "suggested_text": "data = [1, 2, 3]\ntoylib.run(data)", "explanation": "define data first"}))
    run_guide(SPEC, Config(home=out), store, FakeClient([cls, fix]), _FakeSandbox, fetcher)
    (out / "report.md").write_text(guide_report_md(store, SPEC["id"]), encoding="utf-8")
    (out / "results.html").write_text(results_page_html(store, [SPEC["id"]]), encoding="utf-8")
    print(f"Demo written to {out}\n  report.md    the report a maintainer-facing reader would see\n  results.html open this in a browser")
    return out


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
