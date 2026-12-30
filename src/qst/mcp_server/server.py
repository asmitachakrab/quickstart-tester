"""Minimal MCP server over stdio (JSON-RPC 2.0), brief 20 M6. READ-ONLY: it exposes stored findings and reports so an assistant can
look them up. It cannot run guides, write files, or post anything (decision D12)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from qst.report.render import finding_dict, guide_report_md
from qst.store import Store

TOOLS = [
    {"name": "list_findings", "description": "List stored findings for a guide id (read-only).",
     "inputSchema": {"type": "object", "properties": {"guide_id": {"type": "string"}}, "required": ["guide_id"]}},
    {"name": "get_report", "description": "Markdown report for a guide id (read-only).",
     "inputSchema": {"type": "object", "properties": {"guide_id": {"type": "string"}}, "required": ["guide_id"]}},
]


def handle(store: Store, msg: dict) -> dict | None:
    mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
    if mid is None:            # notification
        return None

    def ok(result): return {"jsonrpc": "2.0", "id": mid, "result": result}
    def err(code, text): return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": text}}

    if method == "initialize":
        return ok({"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "quickstart-tester", "version": "0.1.0"}})
    if method == "tools/list":
        return ok({"tools": TOOLS})
    if method == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        gid = str(args.get("guide_id", ""))
        if name == "list_findings":
            text = json.dumps([finding_dict(store, f) for f in store.findings_for(gid)], indent=1)
        elif name == "get_report":
            text = guide_report_md(store, gid)
        else:
            return err(-32601, f"unknown tool {name}")
        return ok({"content": [{"type": "text", "text": text}]})
    return err(-32601, f"method not found: {method}")


def serve(store: Store, stdin=sys.stdin, stdout=sys.stdout) -> None:
    for line in stdin:
        if not line.strip():
            continue
        try:
            resp = handle(store, json.loads(line))
        except Exception as e:  # noqa: BLE001 a bad request must not kill the server
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": f"{type(e).__name__}"}}
        if resp is not None:
            stdout.write(json.dumps(resp) + "\n")
            stdout.flush()


def main(home: str = "runs") -> None:
    serve(Store(Path(home)))
