"""Normalise output that legitimately varies (brief 6.3 oracle): timestamps, addresses, versions, temp paths, durations."""
from __future__ import annotations

import doctest
import re

_RULES = [
    (re.compile(r"\x1b\[[0-9;]*m"), ""),                                              # ANSI colour
    (re.compile(r"0x[0-9a-fA-F]{4,}"), "0xADDR"),                                      # memory addresses
    (re.compile(r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:?\d{2})?"), "<TIMESTAMP>"),
    (re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.IGNORECASE), "<UUID>"),
    (re.compile(r"\bin \d+(\.\d+)?\s*(ms|s|sec|seconds)\b"), "in <DURATION>"),
    (re.compile(r"\b\d+(\.\d+)?\s*(ms|seconds)\b"), "<DURATION>"),
    (re.compile(r"\b\d+\.\d+\.\d+([.\-+]\w+)*\b"), "<VERSION>"),
    (re.compile(r"(/tmp|/var/folders|C:\\Users\\[^\\\s]+\\AppData\\Local\\Temp)[^\s'\"]*"), "<TMPPATH>"),
]


def normalize(text: str) -> str:
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    for rx, repl in _RULES:
        t = rx.sub(repl, t)
    return "\n".join(ln.rstrip() for ln in t.strip().splitlines())


def outputs_match(want: str, got: str) -> bool:
    """True when nothing is shown, or the normalised texts agree, or they agree under doctest ellipsis rules."""
    if not want.strip():
        return True
    w, g = normalize(want), normalize(got)
    if w == g:
        return True
    return doctest.OutputChecker().check_output(w + "\n", g + "\n", doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE)
