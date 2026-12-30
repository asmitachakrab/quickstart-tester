"""Host-process sandbox: NO isolation. Only for (a) unit tests and (b) a disposable CI runner that is itself thrown away.

Never use it on a machine with personal or employer data (brief 16, decision D3). It refuses to start unless the caller says the
host is disposable or the test explicitly allows it.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from qst.config import Limits, NetworkPolicy
from qst.sandbox.base import CommandResult, SandboxError


class LocalSandbox:
    image_digest = "local-process-no-isolation"

    def __init__(self, allow_unsafe: bool = False):
        self.allow_unsafe = allow_unsafe or os.environ.get("QST_DISPOSABLE_HOST") == "1"
        self.root: Path | None = None
        self.limits: Limits | None = None
        self.network_enforced = False

    def start(self, image: str, limits: Limits, network: NetworkPolicy) -> None:
        if not self.allow_unsafe:
            raise SandboxError("LocalSandbox has no isolation. Set QST_DISPOSABLE_HOST=1 only on a disposable machine "
                               "(for example a CI runner), or use DockerSandbox.")
        self.root = Path(tempfile.mkdtemp(prefix="qst-sbx-"))
        self.limits = limits

    def _p(self, path: str) -> Path:
        if self.root is None:
            raise SandboxError("sandbox not started")
        p = (self.root / path).resolve() if not os.path.isabs(path) else Path(path).resolve()
        if self.root.resolve() not in p.parents and p != self.root.resolve():
            raise SandboxError(f"path outside the work folder: {path}")
        return p

    def run(self, command: str, timeout_s: int, cwd: str | None = None) -> CommandResult:
        wd = self._p(cwd) if cwd else self.root
        env = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ("KEY", "TOKEN", "SECRET", "PASSWORD"))}
        env["HOME"] = str(self.root)
        t0 = time.time()
        try:
            r = subprocess.run(command, shell=True, cwd=wd, env=env, capture_output=True, text=True, errors="replace",
                               timeout=timeout_s)
            out = (r.stdout or "") + (r.stderr or "")
            cap = self.limits.max_output_bytes if self.limits else 200_000
            return CommandResult(exit_code=r.returncode, output=out[:cap], duration=time.time() - t0)
        except subprocess.TimeoutExpired as e:
            return CommandResult(exit_code=None, output=str(e.stdout or "")[-2000:], duration=timeout_s, timed_out=True)

    def write_file(self, path: str, content: str) -> None:
        p = self._p(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def read_file(self, path: str, max_bytes: int) -> str:
        return self._p(path).read_bytes()[:max_bytes].decode("utf-8", "replace")

    def list_dir(self, path: str) -> list[str]:
        return sorted(x.name for x in self._p(path).iterdir())

    def destroy(self) -> None:
        if self.root:
            shutil.rmtree(self.root, ignore_errors=True)
            self.root = None
