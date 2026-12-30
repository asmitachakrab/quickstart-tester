"""Set P (brief 14): take a guide that works and inject one KNOWN fault, so the right answer is known by construction.
Mutators are pure functions over a ReplayScript and return (new_script, truth) where truth says what a correct tool must report."""
from __future__ import annotations

import re

from qst.models import ReplayScript, StepKind


def _first_python(s: ReplayScript) -> int | None:
    return next((i for i, st in enumerate(s.steps) if st.kind in (StepKind.PYTHON, StepKind.REPL)), None)


def drop_install(s: ReplayScript):
    """Guide forgets the install line."""
    n = s.model_copy(deep=True)
    n.install_cmd, n.install_source = None, "MUTATED"
    return n, {"class": "GUIDE_FAULT", "sub_type": "wrong_install_command", "step": "install"}


def undefined_variable(s: ReplayScript):
    """Delete the first line that assigns a name used later."""
    n = s.model_copy(deep=True)
    for st in n.steps:
        lines = st.content.splitlines()
        for i, ln in enumerate(lines):
            m = re.match(r"^(\w+)\s*=\s*[^=]", ln)
            if m and any(m.group(1) in l2 for l2 in lines[i + 1:]):
                st.content = "\n".join(lines[:i] + lines[i + 1:])
                return n, {"class": "GUIDE_FAULT", "sub_type": "undefined_variable", "step": st.id}
    return None


def wrong_import(s: ReplayScript):
    n = s.model_copy(deep=True)
    for st in n.steps:
        m = re.search(r"^(from|import)\s+(\w+)", st.content, re.MULTILINE)
        if m and m.group(2) == s.package.replace("-", "_"):
            st.content = st.content.replace(m.group(2), m.group(2) + "_x", 1)
            return n, {"class": "GUIDE_FAULT", "sub_type": "wrong_import", "step": st.id}
    return None


def wrong_filename(s: ReplayScript):
    n = s.model_copy(deep=True)
    for st in n.steps:
        m = re.search(r"""open\(['"]([\w./-]+)['"]""", st.content)
        if m:
            st.content = st.content.replace(m.group(1), "missing_" + m.group(1), 1)
            return n, {"class": "GUIDE_FAULT", "sub_type": "wrong_path_or_filename", "step": st.id}
    return None


def pin_old_version(s: ReplayScript):
    n = s.model_copy(deep=True)
    n.install_cmd, n.install_source = f"pip install {s.package}==0.0.1", "MUTATED"
    return n, {"class": "GUIDE_FAULT", "sub_type": "version_conflict", "step": "install"}


def reorder_steps(s: ReplayScript):
    """Swap the first two python steps."""
    idx = [i for i, st in enumerate(s.steps) if st.kind in (StepKind.PYTHON, StepKind.REPL)]
    if len(idx) < 2:
        return None
    n = s.model_copy(deep=True)
    a, b = idx[0], idx[1]
    n.steps[a], n.steps[b] = n.steps[b], n.steps[a]
    return n, {"class": "GUIDE_FAULT", "sub_type": "missing_step", "step": n.steps[a].id}


MUTATORS = {"drop_install": drop_install, "undefined_variable": undefined_variable, "wrong_import": wrong_import,
            "wrong_filename": wrong_filename, "pin_old_version": pin_old_version, "reorder_steps": reorder_steps}


def mutate_all(s: ReplayScript) -> dict[str, tuple[ReplayScript, dict]]:
    out = {}
    for name, fn in MUTATORS.items():
        r = fn(s)
        if r is not None:
            out[name] = r
    return out
