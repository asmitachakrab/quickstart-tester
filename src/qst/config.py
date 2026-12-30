"""Configuration and limits. Nothing here holds a secret; API keys come from the environment at call time."""
from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel, Field


class Limits(BaseModel):
    """Per-guide limits (brief 17). Hitting one ends the run as budget_exceeded, never as a guide fault."""
    max_steps: int = 200
    max_tool_calls: int = 150
    max_wall_seconds: int = 1800
    max_tokens: int = 400_000
    max_cost: float | None = None       # unit: whatever the price table uses; None = unlimited (set after M2 measurement)
    memory_mb: int = 2048
    cpus: float = 2.0
    pids: int = 512
    disk_mb: int = 4096
    max_output_bytes: int = 200_000


class NetworkPolicy(BaseModel):
    """Allow-list egress (brief 16). Hosts are matched exactly or as suffix with a leading dot."""
    allow_hosts: list[str] = Field(default_factory=lambda: [
        "pypi.org", "files.pythonhosted.org", "github.com", "raw.githubusercontent.com", "codeload.github.com",
    ])
    guide_hosts: list[str] = Field(default_factory=list)  # added per guide from its own URLs
    read_only: bool = True


class Config(BaseModel):
    home: Path = Field(default_factory=lambda: Path(os.environ.get("QST_HOME", "runs")))
    model: str | None = Field(default_factory=lambda: os.environ.get("QST_MODEL"))
    price_in_per_mtok: float | None = None   # set from the provider's current price page; never guessed
    price_out_per_mtok: float | None = None
    python_version: str = "3.12"
    sandbox_image: str = "python:3.12-slim"  # digest must be recorded per run
    limits: Limits = Field(default_factory=Limits)
    network: NetworkPolicy = Field(default_factory=NetworkPolicy)
    drafts_per_project_cap: int = 3

    def db_path(self) -> Path:
        return self.home / "qst.sqlite"
