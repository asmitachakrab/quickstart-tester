"""Narrow, read-only lookups for the diagnoser (brief 6.5): release history and changelog from PyPI/GitHub, and a search inside the
installed package in the sandbox. Results are untrusted data."""
from __future__ import annotations

import json
import re

from qst.fetch.fetcher import Fetcher, FetchError
from qst.sandbox.base import Sandbox

_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def get_release_history(fetcher: Fetcher, package: str, limit: int = 12) -> str:
    if not _NAME.match(package):
        return "invalid package name"
    try:
        data = json.loads(fetcher.get(f"https://pypi.org/pypi/{package}/json").text)
    except (FetchError, ValueError) as e:
        return f"unavailable: {e}"
    rel = data.get("releases", {})
    rows = []
    for v, files in rel.items():
        if files:
            rows.append((files[0].get("upload_time", ""), v))
    rows.sort()
    return "\n".join(f"{v}  {t}" for t, v in rows[-limit:])


def get_changelog(fetcher: Fetcher, project_urls: dict | None, max_chars: int = 4000) -> str:
    """Fetch a changelog URL only when the package metadata names one on an allowed host."""
    for k, u in (project_urls or {}).items():
        named = any(w in k.lower() for w in ("change", "release", "history"))
        if named and u.startswith(("https://github.com/", "https://raw.githubusercontent.com/")):
            try:
                return fetcher.get(u).text[:max_chars]
            except FetchError as e:
                return f"unavailable: {e}"
    return "no changelog url found in package metadata"


def search_installed_package(sbx: Sandbox, package: str, term: str, max_chars: int = 3000) -> str:
    """grep inside the installed package only. term and package are validated; no shell metacharacters pass."""
    if not _NAME.match(package) or not re.match(r"^[\w .:=()\[\]-]{1,80}$", term):
        return "rejected: invalid argument"
    mod = package.replace("-", "_")
    cmd = (f"python - <<'EOF'\nimport importlib.util,os,re,sys\nspec=importlib.util.find_spec({mod!r})\n"
           f"root=os.path.dirname(spec.origin) if spec and spec.origin else None\nhits=[]\n"
           f"for d,_,fs in os.walk(root or '.'):\n  for f in fs:\n    if f.endswith('.py'):\n      p=os.path.join(d,f)\n"
           f"      for i,l in enumerate(open(p,errors='replace'),1):\n        if {term!r} in l:\n          hits.append(f'{{p}}:{{i}}: {{l.strip()[:160]}}')\n"
           f"print('\\n'.join(hits[:40]) or 'no matches')\nEOF")
    return sbx.run(cmd, 60).output[:max_chars]
