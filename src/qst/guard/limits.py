"""Budget tracking (brief 17). Raises BudgetExceeded; callers record limits_hit and end the run as budget_exceeded."""
from __future__ import annotations

import time

from qst.config import Config, Limits


class BudgetExceeded(Exception):
    def __init__(self, which: str):
        super().__init__(f"limit hit: {which}")
        self.which = which


class Budget:
    def __init__(self, limits: Limits, cfg: Config | None = None, clock=time.monotonic):
        self.limits, self.cfg, self.clock = limits, cfg, clock
        self.start = clock()
        self.steps = 0
        self.tool_calls = 0
        self.tokens_in = 0
        self.tokens_out = 0

    @property
    def cost(self) -> float | None:
        c = self.cfg
        if not c or c.price_in_per_mtok is None or c.price_out_per_mtok is None:
            return None  # unknown price: cost is not invented
        return (self.tokens_in * c.price_in_per_mtok + self.tokens_out * c.price_out_per_mtok) / 1_000_000

    def check(self) -> None:
        l = self.limits
        if self.steps > l.max_steps:
            raise BudgetExceeded("max_steps")
        if self.tool_calls > l.max_tool_calls:
            raise BudgetExceeded("max_tool_calls")
        if self.clock() - self.start > l.max_wall_seconds:
            raise BudgetExceeded("max_wall_seconds")
        if self.tokens_in + self.tokens_out > l.max_tokens:
            raise BudgetExceeded("max_tokens")
        if l.max_cost is not None and self.cost is not None and self.cost > l.max_cost:
            raise BudgetExceeded("max_cost")

    def add_step(self) -> None:
        self.steps += 1
        self.check()

    def add_tool_call(self) -> None:
        self.tool_calls += 1
        self.check()

    def add_tokens(self, tin: int, tout: int) -> None:
        self.tokens_in += tin
        self.tokens_out += tout
        self.check()
