"""Docker sandbox (decision D3 options a and b). Controls follow the threat model: non-root, no host mounts, no secrets,
CPU/memory/pids limits, all capabilities dropped, destroyed after the run.

Status: command construction is unit-tested with a fake runner. It has NOT been run against a real Docker daemon in this
repository's environment (Docker is not installed on the development machine). Egress allow-listing is done by pointing the
container at an allow-list proxy (qst.guard.proxy); without a proxy the network is left on and this is logged as a gap.
"""
from __future__ import annotations

import subprocess
import time
import uuid
from collections.abc import Callable

from qst.config import Limits, NetworkPolicy
from qst.sandbox.base import CommandResult, SandboxError

Runner = Callable[[list[str], int | None, bytes | None], subprocess.CompletedProcess]


def _default_runner(args: list[str], timeout: int | None, stdin: bytes | None) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, input=stdin, timeout=timeout)


class DockerSandbox:
    def __init__(self, runner: Runner = _default_runner, proxy_url: str | None = None):
        self.runner, self.proxy_url = runner, proxy_url
        self.name = f"qst-{uuid.uuid4().hex[:12]}"
        self.image_digest = "unknown"
        self.network_enforced = bool(proxy_url)
        self.started = False

    def run_args(self, image: str, limits: Limits, network: NetworkPolicy) -> list[str]:
        args = ["docker", "run", "-d", "--rm", "--name", self.name, "--user", "1000:1000", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", "--memory", f"{limits.memory_mb}m", "--cpus", str(limits.cpus),
                "--pids-limit", str(limits.pids), "--tmpfs", f"/work:rw,size={limits.disk_mb}m,uid=1000", "-w", "/work"]
        if self.proxy_url:
            args += ["-e", f"HTTP_PROXY={self.proxy_url}", "-e", f"HTTPS_PROXY={self.proxy_url}"]
        args += [image, "sleep", "infinity"]
        return args

    def start(self, image: str, limits: Limits, network: NetworkPolicy) -> None:
        r = self.runner(self.run_args(image, limits, network), 120, None)
        if r.returncode != 0:
            raise SandboxError(f"docker run failed: {r.stderr.decode('utf-8', 'replace')[:300]}")
        self.started = True
        insp = self.runner(["docker", "inspect", "--format", "{{.Image}}", self.name], 30, None)
        if insp.returncode == 0:
            self.image_digest = insp.stdout.decode().strip() or "unknown"

    def run(self, command: str, timeout_s: int, cwd: str | None = None) -> CommandResult:
        args = ["docker", "exec", "-w", cwd or "/work", self.name, "bash", "-lc", f"timeout {timeout_s} bash -c {_q(command)}"]
        t0 = time.time()
        try:
            r = self.runner(args, timeout_s + 15, None)
        except subprocess.TimeoutExpired:
            return CommandResult(exit_code=None, output="", duration=timeout_s, timed_out=True)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        timed = r.returncode == 124
        return CommandResult(exit_code=None if timed else r.returncode, output=out, duration=time.time() - t0, timed_out=timed)

    def write_file(self, path: str, content: str) -> None:
        r = self.runner(["docker", "exec", "-i", self.name, "bash", "-c", f"mkdir -p \"$(dirname {_q(path)})\" && cat > {_q(path)}"],
                        60, content.encode("utf-8"))
        if r.returncode != 0:
            raise SandboxError(f"write_file failed: {r.stderr.decode('utf-8', 'replace')[:200]}")

    def read_file(self, path: str, max_bytes: int) -> str:
        r = self.runner(["docker", "exec", self.name, "bash", "-c", f"head -c {int(max_bytes)} {_q(path)}"], 60, None)
        if r.returncode != 0:
            raise SandboxError(f"read_file failed: {r.stderr.decode('utf-8', 'replace')[:200]}")
        return r.stdout.decode("utf-8", "replace")

    def list_dir(self, path: str) -> list[str]:
        r = self.runner(["docker", "exec", self.name, "ls", "-1", path], 30, None)
        return r.stdout.decode().split() if r.returncode == 0 else []

    def destroy(self) -> None:
        if self.started:
            self.runner(["docker", "rm", "-f", self.name], 60, None)
            self.started = False


def _q(s: str) -> str:
    return "'" + s.replace("'", "'\"'\"'") + "'"
