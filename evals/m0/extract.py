"""M0 extraction: turn a guide page (HTML or Markdown) into an ordered list of literal steps.

Standard library only. No AI. Every code block on the page is either turned into a step or
recorded as skipped with a reason (the coverage check from the brief, stage 2).
"""
from __future__ import annotations

import doctest
import hashlib
import re
import time
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser

UA = "quickstart-tester-m0/0.1 (documentation test; read-only; low rate)"
_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def robots_allowed(url: str) -> bool:
    """Respect robots.txt for http(s) pages. If robots.txt cannot be read, allow."""
    p = urllib.parse.urlparse(url)
    if p.scheme not in ("http", "https"):
        return True
    host = f"{p.scheme}://{p.netloc}"
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(host + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                rp.parse(r.read().decode("utf-8", "replace").splitlines())
            _robots[host] = rp
        except Exception:
            _robots[host] = None
    rp = _robots[host]
    return True if rp is None else rp.can_fetch(UA, url)


def fetch(url: str, retries: int = 3, timeout: int = 30) -> bytes:
    if not robots_allowed(url):
        raise RuntimeError(f"blocked by robots.txt: {url}")
    last: Exception | None = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # network errors are retried, then reported as ENV
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"fetch failed: {url}: {last}")


def decode_cfemail(hexstr: str) -> str:
    """Cloudflare e-mail protection: first byte is the XOR key for the rest."""
    try:
        b = bytes.fromhex(hexstr)
        return "".join(chr(c ^ b[0]) for c in b[1:])
    except Exception:
        return "[email protected]"


# ---------------------------------------------------------------- HTML blocks
class _PreCollector(HTMLParser):
    """Collect the text of every <pre> element, ignoring copy buttons and line numbers."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.buf: list[str] = []
        self.blocks: list[str] = []
        self.skip: list[list] = []  # [tag, nested_same_tag_count]

    @staticmethod
    def _skippable(tag: str, attrs: list) -> bool:
        cls = (dict(attrs).get("class") or "").lower()
        return tag == "button" or any(k in cls for k in ("copybtn", "linenos", "headerlink", "copy-button"))

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.depth += 1
            if self.depth == 1:
                self.buf = []
            return
        if not self.depth:
            return
        cf = dict(attrs).get("data-cfemail")
        if cf and not self.skip:
            self.buf.append(decode_cfemail(cf))  # site obfuscated an e-mail address; restore the real text
            self.skip.append([tag, 0])
            return
        if self.skip:
            if tag == self.skip[-1][0]:
                self.skip[-1][1] += 1
            return
        if tag == "br":
            self.buf.append("\n")
        elif self._skippable(tag, attrs):
            self.skip.append([tag, 0])

    def handle_endtag(self, tag):
        if tag == "pre" and self.depth:
            self.depth -= 1
            if self.depth == 0:
                text = "".join(self.buf)
                if text.strip():
                    self.blocks.append(text.strip("\n"))
            return
        if self.skip and tag == self.skip[-1][0]:
            if self.skip[-1][1]:
                self.skip[-1][1] -= 1
            else:
                self.skip.pop()

    def handle_data(self, data):
        if self.depth and not self.skip:
            self.buf.append(data)


def html_blocks(html: str) -> list[str]:
    p = _PreCollector()
    p.feed(html)
    return p.blocks


def html_text(html: str) -> str:
    """Rough visible text, used only as a fallback to find an install command."""
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", "\n", html)
    return re.sub(r"&amp;", "&", re.sub(r"&gt;", ">", re.sub(r"&lt;", "<", text)))


# ------------------------------------------------------------- Markdown blocks
_KEEP_LANGS = {"", "python", "py", "pycon", "python3", "bash", "sh", "shell", "console", "text", "zsh"}


def md_blocks(md: str, section: str | None = None) -> list[str]:
    lines = md.splitlines()
    if section:
        start = None
        level = 0
        for i, ln in enumerate(lines):
            m = re.match(r"^(#+)\s*(.+?)\s*#*\s*$", ln)
            if m and m.group(2).strip().lower() == section.strip().lower():
                start, level = i + 1, len(m.group(1))
                break
        if start is None:
            return []
        end = len(lines)
        for j in range(start, len(lines)):
            m = re.match(r"^(#+)\s", lines[j])
            if m and len(m.group(1)) <= level:
                end = j
                break
        lines = lines[start:end]
    blocks: list[str] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^(\s*)(```+|~~~+)\s*([\w+-]*)", lines[i])
        if not m:
            i += 1
            continue
        indent, fence, lang = m.group(1), m.group(2), m.group(3).lower()
        body: list[str] = []
        i += 1
        while i < len(lines) and not lines[i].strip().startswith(fence[:3]):
            ln = lines[i]
            body.append(ln[len(indent):] if ln.startswith(indent) else ln.lstrip())
            i += 1
        i += 1
        if lang in _KEEP_LANGS and "".join(body).strip():
            blocks.append("\n".join(body))
    return blocks


# --------------------------------------------------------------- classification
_SHELL_START = re.compile(
    r"^(\$\s|pip3?\s|python3?\s|py\s|uvicorn\b|pytest\b|hf\b|wget\b|unzip\b|curl\b|virtualenv\b|source\b|"
    r"uv\b|conda\b|mamba\b|brew\b|poetry\b|pipx\b|git\b|cd\b|mkdir\b|touch\b|echo\b|export\b|\.venv|Set-|sudo\b)"
)
_SKIP_START = ("conda", "mamba", "uv ", "brew", "apt", "poetry", "pipx", "pipenv", "sudo", "choco", "winget", "docker", "npm")
_FILE_HEADER = re.compile(r"^#\s*content of\s+(\S+)", re.I)


def first_line(text: str) -> str:
    for ln in text.splitlines():
        if ln.strip():
            return ln.strip()
    return ""


def _looks_like_commands(text: str) -> bool:
    """True if every non-comment line is a bare command (no Python syntax) and the text is not valid Python."""
    import ast
    try:
        ast.parse(text)
        return False
    except SyntaxError:
        pass
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    return bool(lines) and all(re.match(r"^[A-Za-z][\w.-]*(\s+[-\w.:/\[\]=,@*~'\"]+)+\s*$", ln.strip()) and "(" not in ln for ln in lines)


def is_tree_diagram(text: str) -> bool:
    return any(ch in text for ch in "\u251c\u2514\u2502")


def classify(text: str) -> str:
    fl = first_line(text)
    if is_tree_diagram(text):
        return "illustration"
    if fl.startswith(">>>") or re.match(r"^In \[\d+\]:", fl):
        return "repl"
    if _FILE_HEADER.match(fl):
        return "file"
    if _SHELL_START.match(fl) or _looks_like_commands(text):
        return "shell"
    return "python"


def ipython_examples(text: str) -> list[tuple[str, str]]:
    """Parse 'In [n]:' / '   ...:' / 'Out[n]:' blocks into (source, wanted_output) pairs."""
    out: list[tuple[str, str]] = []
    src: list[str] = []
    want: list[str] = []
    mode = None

    def flush():
        if src:
            out.append(("\n".join(src) + "\n", "\n".join(want).strip("\n") + ("\n" if want else "")))

    for ln in text.splitlines():
        m_in = re.match(r"^In \[\d+\]:\s?(.*)$", ln)
        m_cont = re.match(r"^\s*\.\.\.:\s?(.*)$", ln)
        m_out = re.match(r"^Out\[\d+\]:\s?(.*)$", ln)
        if m_in:
            flush()
            src, want, mode = [m_in.group(1)], [], "in"
        elif m_cont and mode == "in":
            src.append(m_cont.group(1))
        elif m_out:
            mode = "out"
            want = [m_out.group(1)] if m_out.group(1) else []
        elif mode == "out":
            want.append(ln)
    flush()
    return [(s.rstrip() + "\n", w) for s, w in out if s.strip()]


def parse_shell(text: str) -> list[dict]:
    lines = text.splitlines()
    prompt_mode = any(ln.startswith("$ ") for ln in lines)
    cmds: list[dict] = []
    cur: dict | None = None
    pending = ""
    for ln in lines:
        if prompt_mode:
            if ln.startswith("$ "):
                cur = {"cmd": ln[2:].strip(), "want": []}
                cmds.append(cur)
            elif cur is not None:
                cur["want"].append(ln)
        else:
            s = ln.rstrip()
            if not s.strip() or s.strip().startswith("#"):
                continue
            if pending:
                s = pending + " " + s.strip()
                pending = ""
            if s.endswith("\\"):
                pending = s[:-1].rstrip()
                continue
            cmds.append({"cmd": s.strip(), "want": []})
    for c in cmds:
        c["want"] = "\n".join(c["want"]).strip("\n")
    return cmds


def skip_reason_for_command(cmd: str) -> str | None:
    low = cmd.lower()
    if any(low.startswith(p) for p in _SKIP_START):
        return "alternative installer or OS package manager (not the pip path)"
    if re.search(r"pip3?\s+install\b.*(\s-e\s|--editable|\bhg\+|\bgit\+)", low):
        return "development/editable install alternative (not the user install path)"
    if "venv" in low or "activate" in low or "virtualenv" in low:
        return "runner supplies a fresh venv (allowed newcomer prerequisite)"
    if "\\scripts\\" in low or low.startswith("set-") or "powershell" in low:
        return "Windows-only alternative (runs are Linux)"
    return None


# --------------------------------------------------------------------- steps
def extract_steps(blocks: list[str], page: str, hints: dict | None = None) -> tuple[list[dict], list[dict]]:
    """Return (steps, skipped). Every block ends up in exactly one of the two lists' origin set."""
    hints = hints or {}
    steps: list[dict] = []
    skipped: list[dict] = []
    for bi, text in enumerate(blocks):
        base = {"page": page, "block": bi}
        written = None
        for fh in hints.get("file_hints", []):
            if fh["contains"] in text:
                written = fh["write_to"]
        if written:
            steps.append({**base, "kind": "file", "path": written, "src": text + "\n", "want": "", "via_hint": True})
            continue
        kind = classify(text)
        if kind == "illustration":
            skipped.append({**base, "reason": "directory-tree illustration, not a command"})
            continue
        if kind == "file":
            m = _FILE_HEADER.match(first_line(text))
            steps.append({**base, "kind": "file", "path": m.group(1), "src": text + "\n", "want": "", "via_hint": False})
        elif kind == "repl":
            if first_line(text).startswith(">>>"):
                for ex in doctest.DocTestParser().get_examples(text):
                    steps.append({**base, "kind": "repl", "src": ex.source, "want": ex.want,
                                  "exc": (ex.exc_msg or "").strip() or None})
            else:
                for src, want in ipython_examples(text):
                    steps.append({**base, "kind": "repl", "src": src, "want": want, "exc": None})
        elif kind == "shell":
            made = False
            for c in parse_shell(text):
                why = skip_reason_for_command(c["cmd"])
                if not why and any(k in c["cmd"] for k in hints.get("skip_cmd_contains", [])):
                    why = "interactive command that needs a terminal prompt (spec hint)"
                if why:
                    skipped.append({**base, "cmd": c["cmd"], "reason": why})
                else:
                    steps.append({**base, "kind": "shell", "cmd": c["cmd"], "want": c["want"]})
                made = True
            if not made:
                skipped.append({**base, "reason": "shell block with no command"})
        else:
            steps.append({**base, "kind": "python", "src": text + "\n", "want": ""})
    for n, s in enumerate(steps):
        s["id"] = f"{page}#{n}"
    return steps, skipped


# ------------------------------------------------------------------- install
def _name_re(package: str) -> re.Pattern:
    name = "[-_.]".join(re.escape(part) for part in re.split(r"[-_.]", package))
    return re.compile(r"(?<![\w.-])" + name + r"(?![\w-])", re.I)


_PIP = re.compile(r"\b(?:python3?\s+-m\s+)?pip3?\s+install\b", re.I)


def pick_install(steps: list[dict], package: str) -> dict | None:
    rx = _name_re(package)
    for s in steps:
        if s["kind"] == "shell" and _PIP.search(s["cmd"]) and rx.search(s["cmd"]) and "--pre" not in s["cmd"]:
            return s
    return None


def install_from_text(text: str, package: str) -> str | None:
    rx = _name_re(package)
    for ln in text.splitlines():
        ln = ln.strip().lstrip("$ ").strip()
        if _PIP.search(ln) and rx.search(ln) and "--pre" not in ln and len(ln) < 200:
            return ln
    return None


# --------------------------------------------------------- error signatures
def error_signature(step_id: str, exc_type: str, message: str) -> str:
    """Normalised form of an error: type + message without paths, numbers, hex addresses."""
    msg = message.splitlines()[0] if message else ""
    msg = re.sub(r"0x[0-9a-fA-F]+", "0x?", msg)
    msg = re.sub(r"([A-Za-z]:)?[\\/][\w .\\/-]+", "<path>", msg)
    msg = re.sub(r"\d+(\.\d+)*", "N", msg)
    return f"{step_id}|{exc_type}|{msg.strip()[:160]}"


# -------------------------------------------------------- credentials (round 2)
CRED_PATTERNS = [r"API_KEY", r"api_key\s*=", r"\bAPI[_ ]?TOKEN\b", r"\blogin\(", r"\bAuthorization\b",
                 r"\bhf auth login\b", r"\bhuggingface-cli login\b", r"os\.environ\[[^\]]*(KEY|TOKEN|SECRET)", r"getenv\([^)]*(KEY|TOKEN|SECRET)"]


def needs_credentials(step: dict, extra: list[str] | None = None) -> bool:
    """True if the step text matches the fixed marker list (plus any per-guide markers recorded in the spec)."""
    text = step.get("src") or step.get("cmd") or ""
    pats = CRED_PATTERNS + [re.escape(x) for x in (extra or [])]
    return any(re.search(p, text, re.I) for p in pats)
