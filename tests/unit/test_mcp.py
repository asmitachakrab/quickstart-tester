import io
import json

from qst.mcp_server.server import serve
from qst.models import Confidence, Finding, Guide
from qst.store import Store


def test_initialize_list_and_call_are_read_only(tmp_path):
    st = Store(tmp_path)
    st.put_guide(Guide(id="g", url="http://x", library="toy"))
    st.put_finding(Finding(id="f1", guide_id="g", step_id="s1", confidence=Confidence.REPRODUCED, quote="q"))
    inp = "\n".join(json.dumps(m) for m in [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize"},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "list_findings", "arguments": {"guide_id": "g"}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "post_issue", "arguments": {}}}]) + "\nnot json\n"
    out = io.StringIO()
    serve(st, io.StringIO(inp), out)
    lines = [json.loads(x) for x in out.getvalue().splitlines()]
    assert [m["id"] for m in lines] == [1, 2, 3, 4, None]
    assert {t["name"] for t in lines[1]["result"]["tools"]} == {"list_findings", "get_report"}
    assert "f1" in lines[2]["result"]["content"][0]["text"]
    assert lines[3]["error"]["code"] == -32601         # no posting tool exists
