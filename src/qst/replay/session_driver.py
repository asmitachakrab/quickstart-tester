"""Runs INSIDE the sandbox. Standard library only: it is copied into the sandbox and executed there.

Usage: python session_driver.py script.json result.json
Follows the replay script literally in a fresh venv with a clean HOME, one record per step. No model is involved.
"""
import doctest
import json
import os
import platform
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

MARK = "\x01QST "
STEP_TIMEOUT = 120
INSTALL_TIMEOUT = 900
LONG_RUN_SECONDS = 8
PIP = re.compile(r"\b(?:python3?\s+-m\s+)?pip3?\s+install\b", re.IGNORECASE)

DRIVER = r'''
import sys, json, io, contextlib, traceback
G = {"__name__": "__main__"}
MARK = "\x01QST "
for line in sys.stdin:
    req = json.loads(line)
    out = io.StringIO()
    res = {"ok": True, "exc_type": None, "exc_msg": None}
    try:
        code = compile(req["src"], "<guide>", req["mode"])
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            exec(code, G)
    except SystemExit as e:
        if e.code not in (0, None):
            res = {"ok": False, "exc_type": "SystemExit", "exc_msg": str(e.code)}
    except BaseException as e:
        res = {"ok": False, "exc_type": type(e).__name__, "exc_msg": str(e)}
    res["output"] = out.getvalue()
    sys.__stdout__.write(MARK + json.dumps(res) + "\n")
    sys.__stdout__.flush()
'''


def error_signature(step_id, exc_type, message):
    msg = message.strip().splitlines()[0] if message and message.strip() else ""
    msg = re.sub(r"0x[0-9a-fA-F]+", "0x?", msg)
    msg = re.sub(r"([A-Za-z]:)?[\\/][\w .\\/-]+", "<path>", msg)
    msg = re.sub(r"\d+(\.\d+)*", "N", msg)
    return f"{step_id}|{exc_type}|{msg.strip()[:160]}"


def trunc(s, n=3000):
    return s if len(s) <= 2 * n else s[:n] + "\n...[%d chars cut]...\n" % (len(s) - 2 * n) + s[-n:]


def outputs_match(want, got):
    if not want.strip():
        return True
    return doctest.OutputChecker().check_output(want.rstrip() + "\n", got.rstrip() + "\n",
                                                doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE)


class PyDriver:
    def __init__(self, py, cwd, env, path):
        self.py, self.cwd, self.env, self.path = py, cwd, env, path
        Path(path).write_text(DRIVER, encoding="utf-8")
        self.proc = None
        self.q = queue.Queue()
        self.start()

    def start(self):
        self.proc = subprocess.Popen([self.py, "-u", self.path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, errors="replace", cwd=self.cwd, env=self.env)
        self.q = queue.Queue()
        threading.Thread(target=self._read, args=(self.proc, self.q), daemon=True).start()

    @staticmethod
    def _read(proc, q):
        for line in proc.stdout:
            if line.startswith(MARK):
                q.put(json.loads(line[len(MARK):]))
        q.put(None)

    def run(self, src, mode, timeout):
        try:
            self.proc.stdin.write(json.dumps({"src": src, "mode": mode}) + "\n")
            self.proc.stdin.flush()
            res = self.q.get(timeout=timeout)
        except queue.Empty:
            self.proc.kill()
            self.start()
            return {"ok": False, "timeout": True, "output": "", "exc_type": "Timeout", "exc_msg": "> %ds" % timeout}
        except (BrokenPipeError, OSError):
            res = None
        if res is None:
            self.start()
            return {"ok": False, "output": "", "exc_type": "DriverDied", "exc_msg": "python process exited"}
        return res

    def close(self):
        if self.proc:
            self.proc.kill()


def run_shell(cmd, cwd, env, timeout, long_running):
    exe = "/bin/bash" if os.path.exists("/bin/bash") else None
    is_long = any(cmd.strip().startswith(p) for p in long_running)
    t0 = time.time()
    if is_long:
        p = subprocess.Popen(cmd, shell=True, executable=exe, cwd=cwd, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=(os.name == "posix"))
        try:
            out, _ = p.communicate(timeout=LONG_RUN_SECONDS)
            return {"exit_code": p.returncode, "output": trunc(out), "duration": time.time() - t0, "started": False}
        except subprocess.TimeoutExpired:
            try:
                if os.name == "posix":
                    import signal
                    os.killpg(p.pid, signal.SIGTERM)
                else:
                    p.kill()
            except OSError:
                p.kill()
            out, _ = p.communicate()
            return {"exit_code": None, "output": trunc(out or ""), "duration": time.time() - t0, "started": True}
    try:
        r = subprocess.run(cmd, shell=True, executable=exe, cwd=cwd, env=env, capture_output=True, text=True,
                           errors="replace", timeout=timeout)
        return {"exit_code": r.returncode, "output": trunc((r.stdout or "") + (r.stderr or "")), "duration": time.time() - t0,
                "started": False}
    except subprocess.TimeoutExpired as e:
        return {"exit_code": None, "timeout": True, "output": trunc(str(e.stdout or "")), "duration": timeout, "started": False}


def grade_shell(step, res):
    want = step.get("want", "")
    expects_fail = bool(re.search(r"\b(FAILED|failed|Traceback|Error)\b", want))
    if res.get("started"):
        return "started", None
    if res.get("timeout"):
        return "timeout", "Timeout"
    if res["exit_code"] == 0:
        if want and not outputs_match(want, res["output"]):
            return "output_mismatch", None
        return "pass", None
    if expects_fail:
        return "pass", "expected_failure_shown_in_guide"
    return "fail", "exit %s" % res["exit_code"]


def grade_python(step, res):
    if res.get("timeout"):
        return "timeout", "Timeout"
    if not res["ok"]:
        exc = step.get("exc")
        if exc and res.get("exc_type") and exc.startswith(res["exc_type"]):
            return "pass", "expected_exception_shown_in_guide"
        return "fail", res.get("exc_type")
    if step["kind"] == "repl" and not outputs_match(step.get("want", ""), res.get("output", "")):
        return "output_mismatch", None
    return "pass", None


def main(script_path, result_path):
    script = json.loads(Path(script_path).read_text(encoding="utf-8"))
    out = {"python": sys.version.split()[0], "platform": platform.platform(), "install": None, "steps": [],
           "pip_freeze": [], "status": "ok"}
    work = Path(tempfile.mkdtemp(prefix="qst-session-"))
    guide_dir = work / "guide"
    guide_dir.mkdir()
    home = work / "home"
    home.mkdir()
    venv = work / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    bindir = venv / ("Scripts" if os.name == "nt" else "bin")
    py = str(bindir / ("python.exe" if os.name == "nt" else "python"))
    env = dict(os.environ)
    env.update({"VIRTUAL_ENV": str(venv), "PATH": str(bindir) + os.pathsep + env.get("PATH", ""), "HOME": str(home),
                "USERPROFILE": str(home), "MPLBACKEND": "Agg", "PLOTLY_RENDERER": "json", "PYTHONUNBUFFERED": "1",
                "PIP_DISABLE_PIP_VERSION_CHECK": "1"})
    env.pop("PYTHONHOME", None)
    long_running = script.get("long_running", [])

    def record(step_id, kind, status, **extra):
        out["steps"].append({"step_id": step_id, "kind": kind, "status": status, **extra})

    if script.get("install_cmd"):
        r = run_shell(script["install_cmd"], str(guide_dir), env, INSTALL_TIMEOUT, [])
        ok = r["exit_code"] == 0
        out["install"] = {"cmd": script["install_cmd"], "source": script.get("install_source"), "ok": ok,
                          "order_issue": script.get("order_issue", False)}
        record("install", "shell", "pass" if ok else "fail", exit_code=r["exit_code"], output=r["output"], duration=r["duration"],
               error_signature=None if ok else error_signature("install", "ExitCode", str(r["exit_code"])))
    driver = PyDriver(py, str(guide_dir), env, str(work / "_driver.py"))
    cred = script.get("credentials_step_id")
    cred_hit = False
    for step in script["steps"]:
        sid, kind = step["id"], step["kind"]
        if cred and sid == cred:
            cred_hit = True
        if cred_hit:
            record(sid, kind, "not_tested", note="needs credentials from %s; never counted as pass or fault" % cred)
            continue
        if kind == "file":
            p = guide_dir / step["path"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(step["content"], encoding="utf-8")
            record(sid, kind, "pass", note="wrote %s" % step["path"])
        elif kind == "shell":
            to = INSTALL_TIMEOUT if PIP.search(step["content"]) else STEP_TIMEOUT
            r = run_shell(step["content"], str(guide_dir), env, to, long_running)
            status, note = grade_shell(step, r)
            sig = None
            if status in ("fail", "timeout"):
                tail = r["output"].strip().splitlines()[-1] if r["output"].strip() else ""
                sig = error_signature(sid, status, tail)
            record(sid, kind, status, exit_code=r["exit_code"], output=r["output"], note=note, duration=r["duration"],
                   error_signature=sig)
        else:
            mode = "single" if kind == "repl" else "exec"
            r = driver.run(step["content"], mode, STEP_TIMEOUT)
            status, note = grade_python(step, r)
            sig = None
            if status in ("fail", "timeout"):
                sig = error_signature(sid, r.get("exc_type") or "", r.get("exc_msg") or "")
            record(sid, kind, status, output=trunc(r.get("output", "")), note=note, error_signature=sig)
    driver.close()
    fr = subprocess.run([py, "-m", "pip", "freeze"], capture_output=True, text=True, cwd=str(guide_dir), env=env)
    out["pip_freeze"] = fr.stdout.splitlines()
    Path(result_path).write_text(json.dumps(out), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
