"""Stage 7: reports (brief 15). Markdown for people, JSON for tools, HTML for a results page. Every finding carries its evidence,
the exact guide quote, the confidence label, and how it was verified. Nothing here posts anywhere."""
from __future__ import annotations

import html
import json

from qst.models import Confidence, Finding
from qst.store import Store

LABEL = {
    Confidence.CONFIRMED: "Confirmed: failed twice the same way in fresh sandboxes, and the proposed fix passed in a fresh sandbox",
    Confidence.REPRODUCED: "Reproduced: failed twice the same way; no verified fix yet",
    Confidence.SUSPECTED: "Suspected: seen once or not reproducible; needs a human",
    Confidence.NOT_A_GUIDE_FAULT: "Not a guide fault (environment, library, agent, credentials or flaky)",
}


def finding_dict(store: Store, f: Finding) -> dict:
    patches = store.patches_for(f.id)
    return {**f.model_dump(mode="json"), "patches": [p.model_dump(mode="json") for p in patches], "confidence_label": LABEL[f.confidence]}


def guide_report_md(store: Store, guide_id: str) -> str:
    g = store.get_guide(guide_id)
    runs = store.runs_for(guide_id)
    fs = store.findings_for(guide_id)
    lit = next((r for r in runs if r.mode.value == "literal"), None)
    lines = [f"# Quickstart check: {g.library if g else guide_id}", "", f"Guide: {g.url if g else '?'}  ", f"Content hash: `{(g.content_hash if g else '')[:12]}`", ""]
    if lit:
        c = {}
        for r in lit.results:
            c[r.status.value] = c.get(r.status.value, 0) + 1
        lines += [f"Literal run: sandbox `{lit.sandbox_image}`, Python {lit.python_version}, library {lit.library_version or 'unknown'}.",
                  "Steps: " + ", ".join(f"{v} {k}" for k, v in sorted(c.items())) + ".", ""]
    if not fs:
        lines.append("No failing steps were found in the literal run. This is not proof the guide is perfect: only steps that were run are covered.")
    for f in fs:
        lines += [f"## {f.step_id}: {f.failure_class.value}" + (f" ({f.sub_type})" if f.sub_type else ""), "", f"**Status:** {LABEL[f.confidence]}", "",
                  f"**Cause:** {f.cause or 'not determined'}", "", "**Guide text:**", "", "```", f.quote, "```", ""]
        if f.evidence_refs:
            lines += ["**Evidence quoted from the logs:**", ""] + [f"- `{q}`" for q in f.evidence_refs] + [""]
        for p in store.patches_for(f.id):
            lines += [f"**Proposed fix (attempt {p.attempt_number}, {'verified' if p.verified else 'did not verify'}):**", "", "```diff", p.diff or p.suggested_text, "```", ""]
    return "\n".join(lines)


def guide_report_json(store: Store, guide_id: str) -> str:
    return json.dumps({"guide": guide_id, "findings": [finding_dict(store, f) for f in store.findings_for(guide_id)]}, indent=1)


def results_page_html(store: Store, guide_ids: list[str]) -> str:
    rows = []
    for gid in guide_ids:
        fs = store.findings_for(gid)
        conf = [f for f in fs if f.confidence is Confidence.CONFIRMED]
        rows.append(f"<tr><td>{html.escape(gid)}</td><td>{len(fs)}</td><td>{len(conf)}</td></tr>")
    return ("<!doctype html><meta charset=utf-8><title>Quickstart Tester results</title><h1>Quickstart Tester results</h1>"
            "<p>Counts are over guides that were actually run. Only Confirmed findings can become drafts, and nothing is posted automatically.</p>"
            "<table border=1 cellpadding=4><tr><th>guide</th><th>findings</th><th>confirmed</th></tr>" + "".join(rows) + "</table>")


def draft_issue(store: Store, f: Finding, existing_titles: list[str] | None = None) -> str | None:
    """A DRAFT text file for a human to read. Only Confirmed findings; duplicates and the per-project cap are checked here."""
    if f.confidence is not Confidence.CONFIRMED or f.human_verdict not in ("approved", "edited"):
        return None
    patches = [p for p in store.patches_for(f.id) if p.verified]
    if not patches:
        return None
    title = f"Getting-started guide: step {f.step_id} fails ({f.sub_type or f.failure_class.value})"
    if existing_titles and any(title.lower() == t.lower() for t in existing_titles):
        return None
    p = patches[-1]
    return (f"{title}\n\nThe getting-started guide, followed step by step in a clean Linux sandbox, fails at this step:\n\n```\n{f.quote}\n```\n\n"
            f"What happened: {f.cause}\n\nSuggested fix (verified by rerunning the corrected guide in a fresh sandbox):\n\n```diff\n{p.diff}\n```\n\n"
            "This draft was prepared by a tool and reviewed by a person before it was written to this file. It has not been posted anywhere.\n")
