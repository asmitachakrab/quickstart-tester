"""Allow-list egress proxy (brief 16). A tiny HTTP CONNECT proxy: a request to a host outside the policy gets 403 and an audit record.

Modes mirror the reference guardrail design: off (allow all, no log), report (allow, log would-block), enforce (block, log).
The DECISION function is pure and unit-tested. The socket server is small and is exercised by one loopback test; it has not been
used against a real Docker network yet (see docs/status.md)."""
from __future__ import annotations

import select
import socket
import socketserver
import threading
from collections.abc import Callable

from qst.config import NetworkPolicy
from qst.guard.network import is_allowed

MODES = ("off", "report", "enforce")


def decide(host: str, policy: NetworkPolicy, mode: str) -> tuple[bool, str]:
    """Returns (allow, audit_action). Every call is audited by the caller, on allow and on block."""
    ok = is_allowed(host, policy)
    if mode == "off":
        return True, "allow_unchecked"
    if ok:
        return True, "allow"
    return (True, "would_block") if mode == "report" else (False, "block")


class _Handler(socketserver.StreamRequestHandler):
    def handle(self):
        srv = self.server
        line = self.rfile.readline(4096).decode("latin1", "replace").strip()
        while True:
            h = self.rfile.readline(4096)
            if h in (b"\r\n", b"\n", b""):
                break
        parts = line.split()
        if len(parts) < 2 or parts[0].upper() != "CONNECT":
            self.wfile.write(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n")
            srv.audit({"action": "reject", "line": line[:120]})
            return
        host, _, port = parts[1].rpartition(":")
        allow, action = decide(host, srv.policy, srv.mode)
        srv.audit({"action": action, "host": host})
        if not allow:
            self.wfile.write(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return
        try:
            up = socket.create_connection((srv.resolve(host), int(port or 443)), timeout=15)
        except OSError:
            self.wfile.write(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            return
        self.wfile.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
        socks = [self.connection, up]
        try:
            while True:
                r, _, _ = select.select(socks, [], [], 30)
                if not r:
                    break
                for s in r:
                    data = s.recv(65536)
                    if not data:
                        return
                    (up if s is self.connection else self.connection).sendall(data)
        finally:
            up.close()


class EgressProxy(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, policy: NetworkPolicy, mode: str = "enforce", audit: Callable[[dict], None] | None = None,
                 addr=("127.0.0.1", 0), resolve: Callable[[str], str] = lambda h: h):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        super().__init__(addr, _Handler)
        self.policy, self.mode, self.audit, self.resolve = policy, mode, audit or (lambda e: None), resolve

    def start(self) -> int:
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return self.server_address[1]
