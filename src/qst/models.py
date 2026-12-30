"""Pydantic schemas (brief section 12.3). Statuses are distinct on purpose: an unscored check is never a pass."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class StepKind(str, Enum):
    SHELL = "shell"
    PYTHON = "python"
    REPL = "repl"
    FILE = "file"
    ENV_VAR = "env_var"
    PROSE = "prose"
    EXPECTED_OUTPUT = "expected_output"


class StepStatus(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    SKIPPED = "skipped"
    NOT_TESTED = "not_tested"
    OUTPUT_MISMATCH = "output_mismatch"
    TIMEOUT = "timeout"
    STARTED = "started"


FAILED = {StepStatus.FAIL, StepStatus.TIMEOUT}


class FailureClass(str, Enum):
    GUIDE_FAULT = "GUIDE_FAULT"
    LIBRARY_BUG = "LIBRARY_BUG"
    ENV_FAULT = "ENV_FAULT"
    AGENT_FAULT = "AGENT_FAULT"
    NEEDS_CREDENTIALS = "NEEDS_CREDENTIALS"
    FLAKY = "FLAKY"
    UNSURE = "UNSURE"


GUIDE_SUBTYPES = [
    "missing_step", "missing_dependency", "outdated_api", "wrong_install_command", "version_conflict",
    "wrong_import", "wrong_path_or_filename", "wrong_expected_output", "undefined_variable",
    "platform_assumption",
]


class Confidence(str, Enum):
    CONFIRMED = "confirmed"
    REPRODUCED = "reproduced"
    SUSPECTED = "suspected"
    NOT_A_GUIDE_FAULT = "not_a_guide_fault"


class RunMode(str, Enum):
    LITERAL = "literal"
    AGENT = "agent"
    VERIFY_ORIGINAL = "verify_original"
    VERIFY_PATCHED = "verify_patched"
    BASELINE_B1 = "baseline_b1"
    BASELINE_B2 = "baseline_b2"


class RunStatus(str, Enum):
    OK = "ok"
    FETCH_FAILED = "fetch_failed"
    EXTRACT_FAILED = "extract_failed"
    ENV_FAILED = "env_failed"
    BUDGET_EXCEEDED = "budget_exceeded"
    PARTIAL = "partial"


class Guide(BaseModel):
    id: str
    url: str
    library: str
    pip_name: str | None = None
    source_repo: str | None = None
    source_path: str | None = None
    content_hash: str = ""
    fetched_at: str = Field(default_factory=now)
    format: str = "html"  # html | md


class Step(BaseModel):
    id: str
    guide_id: str = ""
    order: int = 0
    kind: StepKind
    content: str = ""            # command, code, or file body
    path: str | None = None      # for FILE steps
    language: str | None = None
    want: str = ""               # expected output shown by the guide
    exc: str | None = None       # expected exception line shown by the guide
    source_span: str = ""        # page#block so a finding can quote the guide
    needs_interpretation: bool = False
    optional: bool = False
    depends_on: list[str] = Field(default_factory=list)
    chosen_alternative: str | None = None


class SkippedBlock(BaseModel):
    source_span: str
    reason: str
    text: str = ""


class ReplayScript(BaseModel):
    """Ordered literal commands and files taken from the guide (brief 6.3). No model output goes in here."""
    guide_id: str
    content_hash: str = ""
    package: str
    install_cmd: str | None = None
    install_source: str = "none"   # guide | install_page | DEVIATION
    steps: list[Step] = Field(default_factory=list)
    skipped: list[SkippedBlock] = Field(default_factory=list)
    python_version: str = "3.12"
    credentials_step_id: str | None = None   # this step and all later ones are recorded not_tested
    order_issue: bool = False                # guide shows code before its install instruction
    long_running: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=now)

    def digest(self) -> str:
        body = self.model_dump(mode="json", exclude={"created_at"})
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


class StepResult(BaseModel):
    run_id: str = ""
    step_id: str
    status: StepStatus
    exit_code: int | None = None
    output: str = ""
    duration: float = 0.0
    error_signature: str | None = None
    note: str | None = None


class Run(BaseModel):
    id: str
    guide_id: str
    mode: RunMode = RunMode.LITERAL
    sandbox_image: str = ""
    python_version: str = ""
    library_version: str = ""
    started_at: str = Field(default_factory=now)
    ended_at: str | None = None
    status: RunStatus = RunStatus.OK
    tokens_in: int = 0
    tokens_out: int = 0
    cost: float | None = None
    limits_hit: list[str] = Field(default_factory=list)
    results: list[StepResult] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class Deviation(BaseModel):
    id: str = ""
    run_id: str = ""
    step_id: str
    kind: str
    action_taken: str
    reason: str
    evidence: str = ""


class Patch(BaseModel):
    id: str
    finding_id: str
    suggested_text: str = ""       # replacement text for the guide quote
    diff: str = ""
    attempt_number: int = 1
    verify_run_id: str | None = None
    verified: bool = False


class Finding(BaseModel):
    id: str
    guide_id: str
    step_id: str
    failure_class: FailureClass = FailureClass.UNSURE
    sub_type: str | None = None
    cause: str = ""
    evidence_refs: list[str] = Field(default_factory=list)
    confidence: Confidence = Confidence.SUSPECTED
    patch_id: str | None = None
    human_verdict: str | None = None   # approved | rejected | edited
    human_note: str | None = None
    quote: str = ""
    original_run_ids: list[str] = Field(default_factory=list)
    patched_run_id: str | None = None


class TraceEvent(BaseModel):
    run_id: str
    time: str = Field(default_factory=now)
    stage: str
    type: str
    payload: dict = Field(default_factory=dict)
