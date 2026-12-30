"""Error signature: a normalised form of an error, so 'fails twice in the same way' is decidable (brief 12.3)."""
from __future__ import annotations

import re


def error_signature(step_id: str, exc_type: str, message: str) -> str:
    msg = message.strip().splitlines()[0] if message and message.strip() else ""
    msg = re.sub(r"0x[0-9a-fA-F]+", "0x?", msg)
    msg = re.sub(r"([A-Za-z]:)?[\\/][\w .\\/-]+", "<path>", msg)
    msg = re.sub(r"\d+(\.\d+)*", "N", msg)
    return f"{step_id}|{exc_type}|{msg.strip()[:160]}"


def same_failure(a: str | None, b: str | None) -> bool:
    return bool(a) and a == b
