import json

import pytest
from pydantic import BaseModel

from qst.config import Limits
from qst.guard.limits import Budget
from qst.llm.client import (
    AnthropicClient,
    FakeClient,
    LLMError,
    LLMRequest,
    RecordingClient,
    ReplayClient,
    StageError,
    complete_json,
    text_response,
    tool_response,
)


class Out(BaseModel):
    a: int


def req(**kw):
    return LLMRequest(stage="t", system="s", messages=[{"role": "user", "content": "hi"}], **kw)


def test_complete_json_valid_fenced_and_budget_counted():
    b = Budget(Limits())
    out = complete_json(FakeClient([text_response('```json\n{"a": 3}\n```', 5, 7)]), req(), Out, budget=b)
    assert out.a == 3 and b.tokens_in == 5 and b.tokens_out == 7


def test_complete_json_retries_once_then_fails_the_stage():
    c = FakeClient([text_response("not json"), text_response('{"a": 1}')])
    assert complete_json(c, req(), Out).a == 1
    assert "not valid JSON" in c.calls[1].messages[-1]["content"]
    with pytest.raises(StageError):
        complete_json(FakeClient([text_response("x"), text_response("y")]), req(), Out)


def test_record_and_replay_roundtrip_and_miss(tmp_path):
    p = tmp_path / "rec.jsonl"
    RecordingClient(FakeClient([text_response("one"), tool_response(("run_command", {"command": "ls"}))]), p).complete(req())
    rc = ReplayClient(p)
    assert rc.complete(req()).text == "one"
    with pytest.raises(LLMError):
        rc.complete(LLMRequest(stage="t", messages=[{"role": "user", "content": "different"}]))


def test_request_key_ignores_stage_label_but_not_content():
    a, b = req(), LLMRequest(stage="other", system="s", messages=[{"role": "user", "content": "hi"}])
    assert a.key() == b.key()
    assert a.key() != LLMRequest(system="s", messages=[{"role": "user", "content": "hi!"}]).key()


def test_anthropic_client_needs_model_and_key_and_redacts(monkeypatch):
    monkeypatch.delenv("QST_MODEL", raising=False)
    with pytest.raises(LLMError):
        AnthropicClient()
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(LLMError):
        AnthropicClient(model="m").complete(req())
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")
    sent = {}

    class Resp:
        def __enter__(s): return s
        def __exit__(s, *a): return False
        def read(s): return json.dumps({"content": [{"type": "text", "text": "ok"}], "usage": {"input_tokens": 3, "output_tokens": 4}, "model": "m"}).encode()

    def opener(http, timeout):
        sent["body"] = json.loads(http.data)
        sent["headers"] = dict(http.header_items())
        return Resp()

    c = AnthropicClient(model="m", opener=opener)
    r = c.complete(LLMRequest(messages=[{"role": "user", "content": "my key is sk-abcdefghijklmnopqrstuv"}]))
    assert r.text == "ok" and r.tokens_in == 3
    assert "sk-abc" not in json.dumps(sent["body"])       # redaction before anything leaves the machine
