"""Stage 1: fetch (brief 9). robots.txt respected, rate limited, generic user agent, raw bytes + content hash stored."""
from __future__ import annotations

import re
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from dataclasses import dataclass
from pathlib import Path

from qst.extract.blocks import sha256

UA = "quickstart-tester/0.1 (documentation test tool; read-only; low rate)"


class FetchError(Exception):
    pass


@dataclass
class Page:
    url: str
    data: bytes
    sha256: str

    @property
    def text(self) -> str:
        return self.data.decode("utf-8", "replace")


class Fetcher:
    def __init__(self, cache_dir: Path | None = None, min_interval_s: float = 1.0, opener=None, sleep=time.sleep,
                 clock=time.monotonic):
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.min_interval_s = min_interval_s
        self._open = opener or self._default_open
        self._sleep, self._clock = sleep, clock
        self._last: dict[str, float] = {}
        self._robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}

    @staticmethod
    def _default_open(url: str, timeout: int = 30) -> bytes:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()

    def _allowed(self, url: str) -> bool:
        p = urllib.parse.urlparse(url)
        if p.scheme not in ("http", "https"):
            return True
        host = f"{p.scheme}://{p.netloc}"
        if host not in self._robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                rp.parse(self._open(host + "/robots.txt").decode("utf-8", "replace").splitlines())
                self._robots[host] = rp
            except (urllib.error.URLError, OSError, ValueError):
                self._robots[host] = None   # unreadable robots.txt: allowed
        rp = self._robots[host]
        return True if rp is None else rp.can_fetch(UA, url)

    def _throttle(self, url: str) -> None:
        host = urllib.parse.urlparse(url).netloc
        wait = self.min_interval_s - (self._clock() - self._last.get(host, -1e9))
        if wait > 0:
            self._sleep(wait)
        self._last[host] = self._clock()

    def _cache_path(self, url: str) -> Path | None:
        return self.cache_dir / sha256(url.encode()) if self.cache_dir else None

    def get(self, url: str, retries: int = 3) -> Page:
        cp = self._cache_path(url)
        if cp and cp.exists():
            data = cp.read_bytes()
            return Page(url, data, sha256(data))
        if not self._allowed(url):
            raise FetchError(f"blocked by robots.txt: {url}")
        last: Exception | None = None
        for i in range(retries):
            self._throttle(url)
            try:
                data = self._open(url)
                if cp:
                    cp.parent.mkdir(parents=True, exist_ok=True)
                    cp.write_bytes(data)
                return Page(url, data, sha256(data))
            except (urllib.error.URLError, OSError, TimeoutError) as e:
                last = e
                self._sleep(min(2 ** i, 8))
        raise FetchError(f"fetch failed: {url}: {last}")


def source_candidates(url: str) -> list[str]:
    """Best-effort guesses for the docs source file (a fix is best expressed as a diff against it). Not a fetch."""
    out: list[str] = []
    p = urllib.parse.urlparse(url)
    if p.netloc == "github.com":
        m = re.match(r"^/([^/]+)/([^/]+)/blob/([^/]+)/(.+)$", p.path)
        if m:
            out.append(f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}/{m.group(3)}/{m.group(4)}")
    if p.netloc.endswith(".readthedocs.io") or p.netloc.endswith(".readthedocs.org"):
        page = p.path.rsplit("/", 1)[-1] or "index.html"
        base = p.path.rsplit("/", 1)[0]
        stem = page.rsplit(".", 1)[0] or "index"
        for ext in ("rst.txt", "md.txt"):
            out.append(f"{p.scheme}://{p.netloc}{base}/_sources/{stem}.{ext}")
    return out
