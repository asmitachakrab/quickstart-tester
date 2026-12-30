import json
import sys

from qst.config import Config
from qst.extract import blocks as B
from qst.extract.steps import CoverageError, build_script, compile_pages
from qst.models import Guide, RunMode, RunStatus, StepKind, StepStatus
from qst.replay import runner, session_driver
from qst.replay.normalize import normalize, outputs_match
from qst.replay.signature import error_signature, same_failure
from qst.sandbox.docker import DockerSandbox
from qst.sandbox.local import LocalSandbox

import pytest

from qst.sandbox.base import SandboxError
from qst.config import Limits, NetworkPolicy

HTML = """<html><pre>pip install toylib</pre><pre>&gt;&gt;&gt; import sys
&gt;&gt;&gt; sys.version_info &gt;= (3, 8)
True</pre><pre># content of notes.txt
hello</pre><pre>&gt;&gt;&gt; 1 / 0
Traceback (most recent call last):
ZeroDivisionError: division by zero</pre></html>"""


def test_compile_pages_coverage_and_kinds():
    g = Guide(id="toy", url="file://x", library="toylib")
    steps, skipped = compile_pages(g, [(HTML, "html", None)])
    assert [s.kind for s in steps] == [StepKind.SHELL, StepKind.REPL, StepKind.REPL, StepKind.FILE, StepKind.REPL]
    assert steps[-1].exc.startswith("ZeroDivisionError")
    assert steps[3].path == "notes.txt"
    assert all(s.source_span.startswith("g0#block") for s in steps)


def test_coverage_error_when_a_block_is_lost(monkeypatch):
    g = Guide(id="toy", url="x", library="toylib")
    orig = B.extract_steps
    monkeypatch.setattr(B, "extract_steps", lambda bl, page, hints=None: ([s for s in orig(bl, page, hints)[0] if s["block"] != 0], []))
    with pytest.raises(CoverageError):
        compile_pages(g, [(HTML, "html", None)])


def test_build_script_install_sources_and_order_issue():
    g = Guide(id="toy", url="x", library="toylib")
    steps, sk = compile_pages(g, [(HTML, "html", None)])
    s = build_script(g, "toylib", steps, sk, [])
    assert s.install_source == "guide" and s.install_cmd == "pip install toylib" and not s.order_issue
    only_code = [x for x in steps if x.kind is StepKind.REPL]
    s2 = build_script(g, "toylib", only_code, [], [])
    assert s2.install_source == "DEVIATION_no_install_command_found" and s2.install_cmd == "pip install toylib"
    late = steps[1:2] + steps[0:1]
    assert build_script(g, "toylib", late, [], []).order_issue


def test_credentials_step_marked():
    g = Guide(id="toy", url="x", library="toylib")
    html = "<pre>pip install toylib</pre><pre>print(1)</pre><pre>client = C(api_key='abc')</pre><pre>print(2)</pre>"
    steps, sk = compile_pages(g, [(html, "html", None)])
    s = build_script(g, "toylib", steps, sk, [], stop_at_credentials=True)
    assert s.credentials_step_id == steps[2].id


def test_normalize_and_match():
    assert normalize("took 0.12s at 2026-01-02T03:04:05Z addr 0x7f12ab34cd") == "took 0.12s at <TIMESTAMP> addr 0xADDR".replace("0.12s", "0.12s")
    assert outputs_match("1 passed in 0.12s", "1 passed in 3.40s")
    assert outputs_match("", "anything")
    assert outputs_match("a ... c", "a b c")
    assert not outputs_match("58", "np.int64(58)")
    assert outputs_match("pytest 9.2.0", "pytest 9.3.1")


def test_signature_matches_driver_copy_and_equality():
    a = error_signature("s1", "ValueError", "bad 12 at /tmp/x.py")
    assert a == session_driver.error_signature("s1", "ValueError", "bad 12 at /tmp/x.py")
    assert same_failure(a, error_signature("s1", "ValueError", "bad 99 at /home/u/y.py"))
    assert not same_failure(a, None) and not same_failure(None, None)


def test_local_sandbox_refuses_without_permission_and_confines_paths(tmp_path):
    with pytest.raises(SandboxError):
        s = LocalSandbox()
        if s.allow_unsafe:  # a CI runner may set the env var; force the refusal path in that case
            s.allow_unsafe = False
        s.start("img", Limits(), NetworkPolicy())
    s = LocalSandbox(allow_unsafe=True)
    s.start("img", Limits(), NetworkPolicy())
    try:
        s.write_file("a/b.txt", "hi")
        assert s.read_file("a/b.txt", 100) == "hi" and s.list_dir("a") == ["b.txt"]
        with pytest.raises(SandboxError):
            s.write_file("../escape.txt", "x")
        with pytest.raises(SandboxError):
            s.read_file("/etc/passwd" if sys.platform != "win32" else "C:/Windows/win.ini", 10)
        assert s.run("echo ok", 20).output.strip() == "ok"
        assert s.run(f'"{sys.executable}" -c "import time; time.sleep(5)"', 1).timed_out
    finally:
        s.destroy()


def test_docker_command_has_the_controls():
    calls = []

    class R:
        def __init__(s, rc=0, out=b""): s.returncode, s.stdout, s.stderr = rc, out, b""

    def fake(args, timeout, stdin):
        calls.append(args)
        return R(0, b"sha256:abc\n" if args[1] == "inspect" else b"")

    d = DockerSandbox(fake, proxy_url="http://host:3128")
    d.start("python:3.12-slim", Limits(), NetworkPolicy())
    run = calls[0]
    for needle in ("--cap-drop", "ALL", "no-new-privileges", "--pids-limit", "--memory", "1000:1000"):
        assert needle in run
    assert not any(a.startswith("-v") or a == "--volume" for a in run)       # no host mounts
    assert "HTTPS_PROXY=http://host:3128" in run
    assert d.image_digest == "sha256:abc"
    d.destroy()
    assert calls[-1][:3] == ["docker", "rm", "-f"]
