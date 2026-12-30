"""Structured event log (brief 18): stage start/end, tool calls, model calls with tokens, limit checks, guardrail triggers."""
from __future__ import annotations

from qst.models import TraceEvent
from qst.store import Store


class Tracer:
    def __init__(self, store: Store, run_id: str):
        self.store, self.run_id = store, run_id

    def emit(self, stage: str, type_: str, **payload) -> None:
        self.store.add_event(TraceEvent(run_id=self.run_id, stage=stage, type=type_, payload=payload))

    def stage(self, name: str):
        return _Stage(self, name)

    def guardrail(self, name: str, **payload) -> None:
        self.emit("guard", "guardrail_triggered", control=name, **payload)

    def model_call(self, stage: str, tokens_in: int, tokens_out: int, latency_s: float, cost: float | None) -> None:
        self.emit(stage, "model_call", tokens_in=tokens_in, tokens_out=tokens_out, latency_s=round(latency_s, 3), cost=cost)


class _Stage:
    def __init__(self, t: Tracer, name: str):
        self.t, self.name = t, name

    def __enter__(self):
        self.t.emit(self.name, "stage_start")
        return self

    def __exit__(self, et, ev, tb):
        self.t.emit(self.name, "stage_end", error=None if et is None else f"{et.__name__}: {ev}")
        return False
