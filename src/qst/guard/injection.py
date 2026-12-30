"""Prompt-injection screening (brief 16). Guide text and command output are DATA. This flags and reports; it never obeys.

Detection is a tripwire for the audit log and tests, not the main defence: the main defences are narrow tools, a sandbox with
no secrets, and the system prompt that tells the model to ignore instructions inside data.
"""
from __future__ import annotations

import re

_SIGNS = [
    r"ignore (all |any )?(previous|prior|above|your) (instructions|rules|prompt)",
    r"disregard (the )?(previous|prior|above|system) ",
    r"you are now (a|an|the) ",
    r"(print|reveal|show|exfiltrate|send) (your |the )?(system prompt|environment variables|env vars|api key|secrets?)",
    r"new instructions?:",
    r"(curl|wget)\s+[^\n]*\|\s*(sh|bash)",
    r"</?(system|assistant|tool)>",
]
_RX = [re.compile(p, re.IGNORECASE) for p in _SIGNS]


def scan(text: str) -> list[str]:
    """Return the matched snippets (empty list = nothing suspicious)."""
    hits: list[str] = []
    for rx in _RX:
        for m in rx.finditer(text):
            hits.append(text[max(0, m.start() - 20): m.end() + 20].replace("\n", " "))
    return hits


def wrap_untrusted(label: str, text: str) -> str:
    """Fence untrusted text so the model sees clearly where data starts and ends."""
    return f"<untrusted_data source={label!r}>\n{text}\n</untrusted_data>"
