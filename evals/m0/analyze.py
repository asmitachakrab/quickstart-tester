"""Compare attempt 1 and attempt 2 of every guide and write a summary table (no AI, no labelling).

A step counts as 'reproduced' only if it failed in BOTH attempts with the same error signature
(brief rule 6.3, decision D6). One failure only is 'single' (possible flaky/ENV). Labelling is human.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

BAD = ("fail", "timeout")


def load(results: Path) -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = {}
    for f in sorted(results.glob("*/result.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        out.setdefault(r["guide"], {})[r["attempt"]] = r
    return out


def compare(runs: dict[int, dict]) -> list[dict]:
    a, b = runs.get(1), runs.get(2)
    rows: list[dict] = []
    if not a or not b:
        return rows
    sb = {s["id"]: s for s in b["steps"]}
    for s in a["steps"]:
        t = sb.get(s["id"])
        fa, fb = s["status"] in BAD, bool(t) and t["status"] in BAD
        if not (fa or fb or s["status"] == "output_mismatch"):
            continue
        if fa and fb:
            kind = "reproduced" if s.get("signature") == t.get("signature") else "different_errors"
        elif fa or fb:
            kind = "single"
        else:
            kind = "output_mismatch"
        rows.append({"step": s["id"], "kind": kind, "a": s["status"], "b": t["status"] if t else "missing",
                     "sig": s.get("signature") or (t or {}).get("signature") or "",
                     "src": (s.get("src") or "").strip().splitlines()[:1]})
    return rows


def main(results: str, out_md: str) -> None:
    data = load(Path(results))
    lines = ["# M0 B0 results (mechanical; labelling is separate)", "",
             "| guide | status a1/a2 | steps | install | reproduced | single | other |", "|---|---|---|---|---|---|---|"]
    detail: list[str] = []
    for gid in sorted(data):
        runs = data[gid]
        rows = compare(runs)
        a, b = runs.get(1, {}), runs.get(2, {})
        n = len(a.get("steps", []))
        inst = (a.get("install") or {}).get("source", "-")
        rep = sum(r["kind"] == "reproduced" for r in rows)
        single = sum(r["kind"] == "single" for r in rows)
        other = len(rows) - rep - single
        lines.append(f"| {gid} | {a.get('status','-')}/{b.get('status','-')} | {n} | {inst} | {rep} | {single} | {other} |")
        for r in rows:
            detail.append(f"- **{gid}** `{r['step']}` {r['kind']} ({r['a']}/{r['b']}): `{r['sig'][:140]}` first line: `{r['src'][:1]}`")
    Path(out_md).write_text("\n".join(lines + ["", "## Candidate failures", ""] + detail) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
