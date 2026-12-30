"""Stage 6a: propose a patch, then check it mechanically before the verifier ever runs it (brief 6.5, decision D4)."""
from __future__ import annotations

import difflib
from typing import Literal

from pydantic import BaseModel, Field

from qst.guard.injection import wrap_untrusted
from qst.llm.client import LLMClient, LLMRequest, StageError, complete_json
from qst.llm.prompts import FIXER_SYSTEM
from qst.models import ReplayScript, Step, StepKind


class Edit(BaseModel):
    op: Literal["replace_step", "insert_before", "set_install"]
    step_id: str | None = None
    kind: Literal["shell", "python"] = "python"
    content: str


class FixProposal(BaseModel):
    edits: list[Edit] = Field(default_factory=list)
    suggested_text: str = ""
    explanation: str = ""


class PatchRejected(Exception):
    pass


def _similar(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def check_sanity(script: ReplayScript, failing_id: str, p: FixProposal) -> None:
    """Rules that stop a 'fix' from passing by cheating. Raises PatchRejected."""
    ids = [s.id for s in script.steps]
    if failing_id not in ids:
        raise PatchRejected("failing step is not in the script")
    pos = ids.index(failing_id)
    if not p.edits:
        raise PatchRejected("no edits")
    if len(p.edits) > 3:
        raise PatchRejected("too many edits (max 3)")
    for e in p.edits:
        body = e.content.strip()
        if not body or body in ("pass", "...", "true", ":", "exit 0"):
            raise PatchRejected("empty or no-op content")
        if e.op == "set_install":
            if not body.startswith(("pip ", "python -m pip ", "uv pip ")):
                raise PatchRejected("install command must be a pip command")
            continue
        if e.step_id not in ids:
            raise PatchRejected(f"unknown step {e.step_id}")
        if ids.index(e.step_id) > pos:
            raise PatchRejected("edit touches a step after the failing one")
        if e.op == "replace_step":
            orig = script.steps[ids.index(e.step_id)].content
            if e.step_id == failing_id and _similar(orig, e.content) < 0.3:
                raise PatchRejected("replacement is unrelated to the original step")
        if e.kind == "shell" and any(t in body for t in ("rm -rf /", "curl ", "wget ", "| sh", "| bash", "sudo ")):
            raise PatchRejected("dangerous or off-allow-list shell content")


def apply_edits(script: ReplayScript, p: FixProposal, tag: str = "fix") -> ReplayScript:
    """Pure function: returns a new script. The original is never modified."""
    s = script.model_copy(deep=True)
    n = 0
    for e in p.edits:
        if e.op == "set_install":
            s.install_cmd, s.install_source = e.content.strip(), "PATCH"
            continue
        idx = next(i for i, st in enumerate(s.steps) if st.id == e.step_id)
        kind = StepKind.SHELL if e.kind == "shell" else StepKind.PYTHON
        if e.op == "replace_step":
            old = s.steps[idx]
            s.steps[idx] = old.model_copy(update={"content": e.content, "kind": kind, "want": "", "exc": None})
        else:
            n += 1
            s.steps.insert(idx, Step(id=f"{tag}{n}", guide_id=s.guide_id, kind=kind, content=e.content, source_span="PATCH"))
    for i, st in enumerate(s.steps):
        st.order = i
    return s


def make_diff(original_text: str, suggested: str, label: str = "guide") -> str:
    return "".join(difflib.unified_diff(original_text.splitlines(True), suggested.splitlines(True), f"a/{label}", f"b/{label}"))


def propose_fix(client: LLMClient, script: ReplayScript, failing_id: str, output: str, cause: str, notes: str = "",
                prior_failures: list[str] | None = None, budget=None, tracer=None) -> FixProposal:
    st = next(s for s in script.steps if s.id == failing_id)
    before = [s for s in script.steps if s.order < st.order][-4:]
    user = ("Guide steps before the failure (data):\n" + wrap_untrusted("guide_steps", "\n---\n".join(f"[{s.id}] {s.content}" for s in before)) +
            f"\n\nFailing step [{st.id}] (data):\n" + wrap_untrusted("guide_step", st.content) +
            f"\n\nInstall command: {script.install_cmd}\nError output (data):\n" + wrap_untrusted("command_output", output[-3000:]) +
            f"\n\nClassifier's cause: {cause}\n" + (f"Lookup notes (data):\n{wrap_untrusted('lookups', notes[:3000])}\n" if notes else "") +
            ("\nEarlier attempts that did not pass verification:\n" + "\n".join(prior_failures) if prior_failures else ""))
    req = LLMRequest(stage="fix", system=FIXER_SYSTEM, messages=[{"role": "user", "content": user}], max_tokens=1200)
    try:
        return complete_json(client, req, FixProposal, budget, tracer)
    except StageError as e:
        raise PatchRejected(str(e)) from e
