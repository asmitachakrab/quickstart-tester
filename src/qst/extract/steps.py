"""Ordinary code compiles extracted blocks into the replay script (brief 9 and 10: the script must be literal)."""
from __future__ import annotations

from qst.extract import blocks as B
from qst.models import Guide, ReplayScript, SkippedBlock, Step, StepKind


class CoverageError(Exception):
    """A code block on the page was neither turned into a step nor skipped with a reason."""


def blocks_for(text: str, fmt: str, section: str | None = None) -> list[str]:
    return B.md_blocks(text, section) if fmt == "md" else B.html_blocks(text)


def _to_step(raw: dict, guide_id: str, order: int) -> Step:
    kind = {"shell": StepKind.SHELL, "python": StepKind.PYTHON, "repl": StepKind.REPL, "file": StepKind.FILE}[raw["kind"]]
    content = raw.get("cmd") if kind is StepKind.SHELL else raw.get("src", "")
    return Step(id=raw["id"], guide_id=guide_id, order=order, kind=kind, content=content or "", path=raw.get("path"),
                want=raw.get("want", "") or "", exc=raw.get("exc"), source_span=f"{raw['page']}#block{raw['block']}")


def compile_pages(guide: Guide, pages: list[tuple[str, str, str | None]], hints: dict | None = None) -> tuple[list[Step], list[SkippedBlock]]:
    """pages = [(text, format, section)]. Raises CoverageError if any block is unaccounted for."""
    steps: list[Step] = []
    skipped: list[SkippedBlock] = []
    for i, (text, fmt, section) in enumerate(pages):
        bl = blocks_for(text, fmt, section)
        raw_steps, raw_skipped = B.extract_steps(bl, f"g{i}", hints)
        seen = {r["block"] for r in raw_steps} | {r["block"] for r in raw_skipped}
        missing = set(range(len(bl))) - seen
        if missing:
            raise CoverageError(f"page g{i}: blocks not accounted for: {sorted(missing)}")
        for r in raw_steps:
            steps.append(_to_step(r, guide.id, len(steps)))
        for r in raw_skipped:
            skipped.append(SkippedBlock(source_span=f"g{i}#block{r['block']}", reason=r["reason"], text=(r.get("cmd") or "")[:200]))
    return steps, skipped


def build_script(guide: Guide, package: str, steps: list[Step], skipped: list[SkippedBlock], install_page_texts: list[str],
                 install_page_steps: list[Step] | None = None, python_version: str = "3.12", credential_markers: list[str] | None = None,
                 stop_at_credentials: bool = False, long_running: list[str] | None = None) -> ReplayScript:
    raw_like = [{"kind": s.kind.value, "cmd": s.content, "id": s.id} for s in steps]
    guide_install = B.pick_install(raw_like, package)
    install_cmd: str | None = None
    install_source = "DEVIATION_no_install_command_found"
    order_issue = False
    if guide_install:
        install_cmd, install_source = guide_install["cmd"], "guide"
        first_use = next((i for i, s in enumerate(steps) if s.kind in (StepKind.PYTHON, StepKind.REPL)), None)
        order_issue = first_use is not None and first_use < next(i for i, s in enumerate(steps) if s.id == guide_install["id"])
    else:
        picked = B.pick_install([{"kind": s.kind.value, "cmd": s.content, "id": s.id} for s in (install_page_steps or [])], package)
        if picked:
            install_cmd, install_source = picked["cmd"], "install_page"
        else:
            for t in install_page_texts:
                found = B.install_from_text(B.html_text(t), package)
                if found:
                    install_cmd, install_source = found, "install_page_text"
                    break
            if not install_cmd:
                install_cmd = f"pip install {package}"     # declared deviation, recorded in install_source
    cred_id = None
    if stop_at_credentials:
        for s in steps:
            if B.needs_credentials({"src": s.content if s.kind is not StepKind.SHELL else "", "cmd": s.content if s.kind is StepKind.SHELL else ""},
                                   credential_markers):
                cred_id = s.id
                break
    return ReplayScript(guide_id=guide.id, content_hash=guide.content_hash, package=package, install_cmd=install_cmd,
                        install_source=install_source, steps=steps, skipped=skipped, python_version=python_version,
                        credentials_step_id=cred_id, order_issue=order_issue, long_running=long_running or [])
