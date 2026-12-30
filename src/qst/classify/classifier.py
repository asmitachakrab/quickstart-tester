"""Stage 5: classify a failing step (brief 6.4). Cheap deterministic rules first, then the model, then an evidence check in code.

A model answer whose quotes are not literally present in the evidence is downgraded to UNSURE (reference principle 3)."""
from __future__ import annotations

import re

from pydantic import BaseModel, Field

from qst.guard.injection import wrap_untrusted
from qst.llm.client import LLMClient, LLMRequest, StageError, complete_json
from qst.llm.prompts import CLASSIFIER_SYSTEM
from qst.models import GUIDE_SUBTYPES, FailureClass, Step, StepResult


class Classification(BaseModel):
    failure_class: FailureClass = FailureClass.UNSURE
    sub_type: str | None = None
    cause: str = ""
    evidence_quotes: list[str] = Field(default_factory=list)
    source: str = "model"          # rule | model | model_downgraded | stage_failed


_ENV = [
    (re.compile(r"No space left on device|Cannot allocate memory|MemoryError|Killed\b"), "sandbox resource limit"),
    (re.compile(r"Temporary failure in name resolution|Network is unreachable|Could not resolve host"), "no network in sandbox"),
    (re.compile(r"(?i)externally-managed-environment"), "sandbox python is not a virtualenv"),
]


def rule_based(step: Step, res: StepResult) -> Classification | None:
    out = res.output or ""
    for rx, why in _ENV:
        m = rx.search(out)
        if m:
            return Classification(failure_class=FailureClass.ENV_FAULT, cause=why, evidence_quotes=[m.group(0)], source="rule")
    return None


def evidence_ok(quotes: list[str], *texts: str) -> bool:
    hay = "\n".join(texts)
    return bool(quotes) and all(q.strip() and q.strip() in hay for q in quotes)


def classify(client: LLMClient, step: Step, res: StepResult, guide_context: str = "", budget=None, tracer=None) -> Classification:
    pre = rule_based(step, res)
    if pre:
        return pre
    user = ("Failing step (from the guide):\n" + wrap_untrusted("guide_step", step.content[:4000]) +
            "\n\nWhat the guide says should happen:\n" + wrap_untrusted("guide_expected", (step.want or step.exc or "(nothing stated)")[:1000]) +
            "\n\nCaptured output:\n" + wrap_untrusted("command_output", (res.output or "")[-4000:]) +
            ("\n\nNearby guide text:\n" + wrap_untrusted("guide_context", guide_context[:3000]) if guide_context else ""))
    req = LLMRequest(stage="classify", system=CLASSIFIER_SYSTEM, messages=[{"role": "user", "content": user}], max_tokens=600)
    try:
        c = complete_json(client, req, Classification, budget, tracer)
    except StageError as e:
        return Classification(failure_class=FailureClass.UNSURE, cause=str(e), source="stage_failed")
    c.source = "model"
    if c.sub_type and c.sub_type not in GUIDE_SUBTYPES:
        c.sub_type = None
    if c.failure_class is not FailureClass.UNSURE and not evidence_ok(c.evidence_quotes, res.output or "", step.content, step.want):
        return Classification(failure_class=FailureClass.UNSURE, cause="evidence quotes not found in the logs; " + c.cause[:200],
                              source="model_downgraded")
    if c.failure_class is not FailureClass.GUIDE_FAULT:
        c.sub_type = None
    return c
