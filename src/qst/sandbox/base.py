"""Sandbox interface (brief 12.4). Every run gets a fresh sandbox; guide code and packages are untrusted."""
from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel

from qst.config import Limits, NetworkPolicy


class CommandResult(BaseModel):
    exit_code: int | None        # None = timed out
    output: str = ""
    duration: float = 0.0
    timed_out: bool = False


class SandboxError(Exception):
    pass


class Sandbox(Protocol):
    image_digest: str

    def start(self, image: str, limits: Limits, network: NetworkPolicy) -> None: ...
    def run(self, command: str, timeout_s: int, cwd: str | None = None) -> CommandResult: ...
    def write_file(self, path: str, content: str) -> None: ...
    def read_file(self, path: str, max_bytes: int) -> str: ...
    def list_dir(self, path: str) -> list[str]: ...
    def destroy(self) -> None: ...
