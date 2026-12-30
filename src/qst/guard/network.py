"""Network allow-list decision (brief 16: data leaving the sandbox). Pure function so it can be tested on its own."""
from __future__ import annotations

from urllib.parse import urlparse

from qst.config import NetworkPolicy


def host_of(url_or_host: str) -> str:
    h = urlparse(url_or_host).hostname if "://" in url_or_host else url_or_host.split(":")[0]
    return (h or "").lower().rstrip(".")


def is_allowed(url_or_host: str, policy: NetworkPolicy) -> bool:
    host = host_of(url_or_host)
    if not host:
        return False
    for allowed in policy.allow_hosts + policy.guide_hosts:
        a = allowed.lower().lstrip(".")
        if host == a or host.endswith("." + a):
            return True
    return False


def policy_for_guide(base: NetworkPolicy, guide_urls: list[str]) -> NetworkPolicy:
    extra = sorted({host_of(u) for u in guide_urls if host_of(u)})
    return base.model_copy(update={"guide_hosts": extra})
