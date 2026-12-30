"""Stage 8: human review (brief 6.6). The review queue is the only way a finding can become a draft. Nothing is sent anywhere."""
from __future__ import annotations

from pathlib import Path

from qst.models import Confidence, Finding
from qst.report.render import draft_issue
from qst.store import Store


class ReviewError(Exception):
    pass


def pending(store: Store, guide_ids: list[str]) -> list[Finding]:
    return [f for g in guide_ids for f in store.findings_for(g) if f.human_verdict is None and f.confidence in (Confidence.CONFIRMED, Confidence.REPRODUCED)]


def decide(store: Store, finding_id: str, verdict: str, note: str = "") -> Finding:
    if verdict not in ("approved", "rejected", "edited"):
        raise ReviewError("verdict must be approved, rejected or edited")
    f = store.get_finding(finding_id)
    if f is None:
        raise ReviewError("no such finding")
    if verdict in ("approved", "edited") and f.confidence is not Confidence.CONFIRMED:
        raise ReviewError("only Confirmed findings can be approved for a draft")
    f.human_verdict, f.human_note = verdict, note
    store.put_finding(f)
    return f


def write_drafts(store: Store, guide_id: str, out_dir: Path, cap: int, existing_titles: list[str] | None = None) -> list[Path]:
    """Write draft files for approved Confirmed findings, at most `cap` per project per call. Returns the paths written."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    titles = list(existing_titles or [])
    for f in store.findings_for(guide_id):
        if len(paths) >= cap:
            break
        text = draft_issue(store, f, titles)
        if text:
            p = out_dir / f"draft-{f.id}.md"
            p.write_text(text, encoding="utf-8")
            titles.append(text.splitlines()[0])
            paths.append(p)
    return paths
