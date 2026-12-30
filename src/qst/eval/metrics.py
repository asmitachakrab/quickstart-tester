"""Metrics (brief 14). Counts are 'x of N' with a Wilson interval; small samples are never reported as plain percentages."""
from __future__ import annotations

import math


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    if n <= 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - m) / d), min(1.0, (c + m) / d)


def fmt_rate(k: int, n: int) -> str:
    if n <= 0:
        return "<NO SCORED CASES>"
    lo, hi = wilson(k, n)
    return f"{k} of {n} (95% CI {lo:.0%} to {hi:.0%})"


def detection_scores(rows: list[dict]) -> dict:
    """rows: {case, injected(bool), flagged_step_correct(bool|None), status: scored|skipped|inconclusive, class_correct(bool|None)}.
    Unscored rows are counted separately and excluded from every rate (principle 1)."""
    scored = [r for r in rows if r.get("status") == "scored"]
    inj = [r for r in scored if r["injected"]]
    clean = [r for r in scored if not r["injected"]]
    tp = sum(1 for r in inj if r.get("flagged_step_correct"))
    fp = sum(1 for r in clean if r.get("flagged_step_correct") is not None and r["flagged_step_correct"] is False and r.get("flagged"))
    cls = [r for r in inj if r.get("flagged_step_correct") and r.get("class_correct") is not None]
    return {"scored": len(scored), "unscored": len(rows) - len(scored),
            "detected": fmt_rate(tp, len(inj)), "false_alarms": fmt_rate(fp, len(clean)),
            "class_correct": fmt_rate(sum(1 for r in cls if r["class_correct"]), len(cls))}
