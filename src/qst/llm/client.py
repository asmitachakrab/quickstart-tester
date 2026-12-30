"""One thin model interface (brief 12.1). The provider sits behind it so it can be swapped and responses recorded and replayed.

Model names and prices are NOT hard-coded here: set QST_MODEL and the price fields in Config from the provider's current pages.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, Field, ValidationError

from qst.guard.redact import redact_obj


class ToolSpec(BaseModel):
    name: str
    description: str
    input_schema: dict


class LLMRequest(BaseModel):
    stage: str = ""
    system: str = ""
    messages: list[dict]
    tools: list[ToolSpec] = Field(default_factory=list)
    max_tokens: int = 2048
    temperature: float = 0.0
    model: str | None = None

    def key(self) -> str:
        body = self.model_dump(mode="json", exclude={"stage"})
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


class LLMResponse(BaseModel):
    content: list[dict]
    stop_reason: str = "end_turn"
    tokens_in: int = 0
    tokens_out: int = 0
    model: str = ""
    latency_s: float = 0.0

    @property
    def text(self) -> str:
        return "".join(b.get("text", "") for b in self.content if b.get("type") == "text")

    @property
    def tool_uses(self) -> list[dict]:
        return [b for b in self.content if b.get("type") == "tool_use"]


class LLMError(Exception):
    pass


class StageError(Exception):
    """A stage could not get a valid structured answer after a retry (brief 17: then the stage fails)."""


class LLMClient(Protocol):
    def complete(self, req: LLMRequest) -> LLMResponse: ...


def text_response(text: str, tin: int = 10, tout: int = 10) -> LLMResponse:
    return LLMResponse(content=[{"type": "text", "text": text}], tokens_in=tin, tokens_out=tout, model="fake")


def tool_response(*calls: tuple[str, dict], tin: int = 10, tout: int = 10) -> LLMResponse:
    blocks = [{"type": "tool_use", "id": f"toolu_{i}", "name": n, "input": inp} for i, (n, inp) in enumerate(calls)]
    return LLMResponse(content=blocks, stop_reason="tool_use", tokens_in=tin, tokens_out=tout, model="fake")


class FakeClient:
    """Scripted responses for tests: a list consumed in order, or a callable(request) -> response."""

    def __init__(self, script):
        self.script, self.calls = script, []

    def complete(self, req: LLMRequest) -> LLMResponse:
        self.calls.append(req)
        if callable(self.script):
            return self.script(req)
        if not self.script:
            raise LLMError("FakeClient script exhausted")
        return self.script.pop(0)


class RecordingClient:
    def __init__(self, inner: LLMClient, path: Path):
        self.inner, self.path = inner, Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def complete(self, req: LLMRequest) -> LLMResponse:
        resp = self.inner.complete(req)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"key": req.key(), "stage": req.stage, "response": resp.model_dump(mode="json")}) + "\n")
        return resp


class ReplayClient:
    """Serves recorded responses so CI runs are free and repeatable. A miss is an error: the prompt changed, re-record."""

    def __init__(self, path: Path):
        self.table: dict[str, list[dict]] = {}
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                o = json.loads(line)
                self.table.setdefault(o["key"], []).append(o["response"])

    def complete(self, req: LLMRequest) -> LLMResponse:
        hits = self.table.get(req.key())
        if not hits:
            raise LLMError(f"no recorded response for request key {req.key()[:12]} (stage {req.stage}); prompt changed? re-record")
        return LLMResponse.model_validate(hits.pop(0) if len(hits) > 1 else hits[0])


class AnthropicClient:
    """Messages API over HTTPS using only the standard library. The key is read from the environment at call time and is never
    stored or logged. Everything sent is passed through the redaction pass first."""

    URL = "https://api.anthropic.com/v1/messages"

    def __init__(self, model: str | None = None, retries: int = 3, timeout: int = 120, opener=None):
        self.model = model or os.environ.get("QST_MODEL")
        if not self.model:
            raise LLMError("no model set: pass model= or set QST_MODEL (check the provider's current model list)")
        self.retries, self.timeout = retries, timeout
        self._open = opener or urllib.request.urlopen

    def complete(self, req: LLMRequest) -> LLMResponse:
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise LLMError("ANTHROPIC_API_KEY is not set")
        body = {"model": req.model or self.model, "max_tokens": req.max_tokens, "temperature": req.temperature,
                "messages": redact_obj(req.messages)}
        if req.system:
            body["system"] = redact_obj(req.system)
        if req.tools:
            body["tools"] = [t.model_dump() for t in req.tools]
        data = json.dumps(body).encode()
        last: Exception | None = None
        for i in range(self.retries):
            http = urllib.request.Request(self.URL, data=data, method="POST", headers={
                "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
            t0 = time.time()
            try:
                with self._open(http, timeout=self.timeout) as r:
                    out = json.loads(r.read())
                u = out.get("usage", {})
                return LLMResponse(content=out.get("content", []), stop_reason=out.get("stop_reason", ""),
                                   tokens_in=u.get("input_tokens", 0), tokens_out=u.get("output_tokens", 0),
                                   model=out.get("model", ""), latency_s=time.time() - t0)
            except urllib.error.HTTPError as e:
                last = e
                if e.code not in (408, 409, 429, 500, 502, 503, 529):
                    raise LLMError(f"HTTP {e.code}") from e
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                last = e
            time.sleep(min(2 ** i, 10))
        raise LLMError(f"model call failed after retries: {type(last).__name__}")


def _strip_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else ""
        if t.rstrip().endswith("```"):
            t = t.rstrip()[:-3]
    return t.strip()


def complete_json(client: LLMClient, req: LLMRequest, model_cls: type[BaseModel], budget=None, tracer=None):
    """Ask for JSON, validate it, retry once with the validation error, then fail the stage (brief 17)."""
    messages = list(req.messages)
    last_err = ""
    for attempt in (1, 2):
        r = client.complete(req.model_copy(update={"messages": messages}))
        if budget:
            budget.add_tokens(r.tokens_in, r.tokens_out)
        if tracer:
            tracer.model_call(req.stage or "llm", r.tokens_in, r.tokens_out, r.latency_s, budget.cost if budget else None)
        try:
            return model_cls.model_validate_json(_strip_fences(r.text))
        except (ValidationError, ValueError) as e:
            last_err = str(e)[:400]
            messages = messages + [{"role": "assistant", "content": r.text or "(empty)"},
                                   {"role": "user", "content": f"That was not valid JSON for the schema. Error: {last_err}\nReturn only the corrected JSON."}]
    raise StageError(f"stage {req.stage}: invalid structured output after retry: {last_err}")
