import socket

import pytest

from qst.config import NetworkPolicy
from qst.guard.proxy import EgressProxy, decide

P = NetworkPolicy()


def test_decide_modes_and_audit_actions():
    assert decide("pypi.org", P, "enforce") == (True, "allow")
    assert decide("evil.example", P, "enforce") == (False, "block")
    assert decide("evil.example", P, "report") == (True, "would_block")
    assert decide("evil.example", P, "off")[0] is True
    assert decide("pypi.org.evil.example", P, "enforce")[0] is False       # suffix trick
    assert decide("evilpypi.org", P, "enforce")[0] is False


def test_bad_mode_rejected():
    with pytest.raises(ValueError):
        EgressProxy(P, "maybe")


def test_loopback_blocks_disallowed_host_and_audits():
    events = []
    px = EgressProxy(P, "enforce", audit=events.append)
    port = px.start()
    try:
        c = socket.create_connection(("127.0.0.1", port), timeout=5)
        c.sendall(b"CONNECT evil.example:443 HTTP/1.1\r\nHost: evil.example\r\n\r\n")
        assert b"403" in c.recv(200)
        c.close()
    finally:
        px.shutdown()
        px.server_close()
    assert events == [{"action": "block", "host": "evil.example"}]
