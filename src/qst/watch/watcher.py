"""Watch mode (brief 20, M6): rerun a saved set of guides on a schedule and report only what CHANGED since last time.

A change = a guide's content hash changed, or a step moved between pass and fail, or a new failing step appeared. The first run
for a guide is a baseline, not an alert. Nothing is sent anywhere: the output is a markdown file for a human."""
from __future__ import annotations

import json
from pathlib import Path

from qst.models import FAILED, Run


def snapshot(guide_hash: str, run: Run) -> dict:
    return {"hash": guide_hash, "steps": {r.step_id: ("fail" if r.status in FAILED else r.status.value) for r in run.results},
            "library_version": run.library_version}


def diff_snapshots(old: dict | None, new: dict) -> list[str]:
    if old is None:
        return ["baseline recorded (first run for this guide)"]
    out = []
    if old["hash"] != new["hash"]:
        out.append("guide text changed")
    if old.get("library_version") != new.get("library_version"):
        out.append(f"library version {old.get('library_version') or '?'} -> {new.get('library_version') or '?'}")
    for sid, st in new["steps"].items():
        before = old["steps"].get(sid)
        if before is None:
            out.append(f"step {sid} is new ({st})")
        elif before != "fail" and st == "fail":
            out.append(f"step {sid} now FAILS (was {before})")
        elif before == "fail" and st != "fail":
            out.append(f"step {sid} no longer fails (was fail)")
    for sid in old["steps"]:
        if sid not in new["steps"]:
            out.append(f"step {sid} disappeared")
    return out


def update_state(state_path: Path, guide_id: str, guide_hash: str, run: Run) -> list[str]:
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    new = snapshot(guide_hash, run)
    changes = diff_snapshots(state.get(guide_id), new)
    state[guide_id] = new
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=1), encoding="utf-8")
    return changes


def render_digest(changes: dict[str, list[str]]) -> str:
    interesting = {g: c for g, c in changes.items() if c and c != ["baseline recorded (first run for this guide)"]}
    lines = ["# Quickstart Tester: what changed", ""]
    if not interesting:
        lines.append("Nothing changed since the last run.")
    for g, c in interesting.items():
        lines += [f"## {g}"] + [f"- {x}" for x in c] + [""]
    return "\n".join(lines)
