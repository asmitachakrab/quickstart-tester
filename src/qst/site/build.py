"""Build the static frontend (brief 20, M6 results page). One HTML file with the data embedded: it opens by double-click and deploys
to any static host (GitHub Pages). Read-only; there is no server and no write path. Counts come from saved files only."""
from __future__ import annotations

import csv
import json
from importlib import resources
from pathlib import Path

from qst.eval.metrics import fmt_rate
from qst.report.render import finding_dict
from qst.store import Store


def _read_csv(p: Path) -> list[dict]:
    return list(csv.DictReader(p.open(encoding="utf-8"))) if p.exists() else []


def m0_data(repo: Path) -> tuple[list[dict], list[dict], str]:
    cats = {r["library"]: r["category"] for r in _read_csv(repo / "evals/datasets/set_r_selection.csv")}
    guides = [{"guide": r["guide"], "round": "round 1", "category": cats.get(r["guide"], ""), "verdict": r["verdict"]}
              for r in _read_csv(repo / "evals/datasets/m0_guide_verdicts.csv")]
    n = len(guides)
    strict = sum(1 for g in guides if g["verdict"] == "strict_fault")
    border = sum(1 for g in guides if g["verdict"] == "borderline_fault")
    clean = sum(1 for g in guides if g["verdict"].startswith("clean"))
    cards = [{"label": "Strict faults (round 1)", "value": f"{strict} of {n}", "sub": fmt_rate(strict, n)},
             {"label": "Strict + borderline", "value": f"{strict + border} of {n}", "sub": fmt_rate(strict + border, n)},
             {"label": "Clean", "value": f"{clean} of {n}", "sub": "includes 4 whose only failures were deliberate error demos"},
             {"label": "Round 2", "value": "Pending", "sub": "20 more guides prepared"}] if n else []
    return guides, cards, ("Gate G0 (about 3 strict faults) was NOT passed in round 1. Labels were made by the assistant from logs and page checks, "
                           "not by a person following each guide.")


def build(repo: Path, out: Path, store: Store | None = None, guide_ids: list[str] | None = None, demo: bool = False) -> Path:
    guides, cards, note = m0_data(repo)
    findings = []
    if store:
        for gid in guide_ids or []:
            findings += [finding_dict(store, f) for f in store.findings_for(gid)]
    if demo:
        status = "DEMO DATA: the example finding further down comes from a scripted fake sandbox and fake model. It measures nothing."
    elif findings:
        status = "Tool findings come from saved runs. Counts cover guides that were actually run."
    else:
        status = ("The full tool has not been run against real guides yet (no model key, no Docker). Only the M0 literal-replay results are real. "
                  "No accuracy or cost numbers exist.")
    data = {"status": status, "cards": cards, "m0_note": note, "guides": guides, "findings": findings}
    blob = json.dumps(data).replace("<", "\\u003c")          # no "<" at all inside the data: cannot close or open a tag
    html = resources.files("qst.site").joinpath("index.html").read_text(encoding="utf-8").replace("__DATA__", blob)
    out.mkdir(parents=True, exist_ok=True)
    p = out / "index.html"
    p.write_text(html, encoding="utf-8")
    return p
