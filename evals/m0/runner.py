"""M0 literal runner (baseline B0): follow a guide exactly as written in a fresh venv, record everything.

Usage:
  python runner.py --list-matrix
  python runner.py --guide numpy --attempt 1 --out results [--spec path/to/guides.json]

No AI. Python and shell steps come straight from the guide page. Every step gets a status of
pass / fail / output_mismatch / timeout / started / skipped. Nothing here decides whether a failure is a
guide fault: that is the human labelling step.
"""
from __future__ import annotations

import argparse
import datetime as dt
import doctest
import json
import os
import platform
import queue
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import extract as X  # noqa: E402

HERE = Path(__file__).parent
MARK = "\x01QST "
STEP_TIMEOUT = 120
INSTALL_TIMEOUT = 900
LONG_RUN_SECONDS = 8

DRIVER = r'''
import sys, json, io, contextlib, traceback
G = {"__name__": "__main__"}
MARK = "\x01QST "
for line in sys.stdin:
    req = json.loads(line)
    out = io.StringIO()
    res = {"ok": True, "exc_type": None, "exc_msg": None, "tb": None}
    try:
        code = compile(req["src"], "<guide>", req["mode"])
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            exec(code, G)
    except SystemExit as e:
        if e.code in (0, None):
            pass
        else:
            res = {"ok": False, "exc_type": "SystemExit", "exc_msg": str(e.code), "tb": None}
    except BaseException as e:
        res = {"ok": False, "exc_type": type(e).__name__, "exc_msg": str(e),
               "tb": traceback.format_exc()[-3000:]}
    res["output"] = out.getvalue()
    sys.__stdout__.write(MARK + json.dumps(res) + "\n")
    sys.__stdout__.flush()
'''


class Driver:
    """A persistent Python process so interactive snippets share state, as a user's REPL would."""

    def __init__(self, py: str, cwd: str, env: dict) -> None:
        self.py, self.cwd, self.env = py, cwd, env
        self.path = Path(cwd).parent / "_driver.py"
        self.path.write_text(DRIVER, encoding="utf-8")
        self.proc: subprocess.Popen | None = None
        self.q: queue.Queue = queue.Queue()
        self.start()

    def start(self) -> None:
        self.proc = subprocess.Popen([self.py, "-u", str(self.path)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, errors="replace", cwd=self.cwd, env=self.env)
        self.q = queue.Queue()
        threading.Thread(target=self._read, args=(self.proc, self.q), daemon=True).start()

    @staticmethod
    def _read(proc, q) -> None:
        for line in proc.stdout:  # type: ignore[union-attr]
            if line.startswith(MARK):
                q.put(json.loads(line[len(MARK):]))
        q.put(None)

    def run(self, src: str, mode: str, timeout: int) -> dict:
        assert self.proc and self.proc.stdin
        try:
            self.proc.stdin.write(json.dumps({"src": src, "mode": mode}) + "\n")
            self.proc.stdin.flush()
            res = self.q.get(timeout=timeout)
        except queue.Empty:
            self.proc.kill()
            self.start()
            return {"ok": False, "timeout": True, "output": "", "exc_type": "Timeout", "exc_msg": f"> {timeout}s"}
        except (BrokenPipeError, OSError):
            res = None
        if res is None:
            self.start()
            return {"ok": False, "output": "", "exc_type": "DriverDied", "exc_msg": "python process exited"}
        return res

    def close(self) -> None:
        if self.proc:
            self.proc.kill()


def trunc(s: str, n: int = 3000) -> str:
    return s if len(s) <= 2 * n else s[:n] + f"\n...[{len(s) - 2 * n} chars cut]...\n" + s[-n:]


def run_shell(cmd: str, cwd: str, env: dict, timeout: int, long_running: list[str]) -> dict:
    exe = "/bin/bash" if os.path.exists("/bin/bash") else None
    is_long = any(cmd.strip().startswith(p) for p in long_running)
    t0 = time.time()
    if is_long:
        p = subprocess.Popen(cmd, shell=True, executable=exe, cwd=cwd, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, errors="replace",
                             start_new_session=(os.name == "posix"))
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
            except Exception:
                p.kill()
            out, _ = p.communicate()
            return {"exit_code": None, "output": trunc(out or ""), "duration": time.time() - t0, "started": True}
    try:
        r = subprocess.run(cmd, shell=True, executable=exe, cwd=cwd, env=env, capture_output=True, text=True,
                           errors="replace", timeout=timeout)
        return {"exit_code": r.returncode, "output": trunc((r.stdout or "") + (r.stderr or "")),
                "duration": time.time() - t0, "started": False}
    except subprocess.TimeoutExpired as e:
        return {"exit_code": None, "timeout": True, "output": trunc(str(e.stdout or "")), "duration": timeout,
                "started": False}


def outputs_match(want: str, got: str) -> bool:
    if not want.strip():
        return True
    flags = doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE
    return doctest.OutputChecker().check_output(want, got, flags)


def grade_shell(step: dict, res: dict) -> tuple[str, str | None]:
    want = step.get("want", "")
    expects_fail = bool(__import__("re").search(r"\b(FAILED|failed|Traceback|Error)\b", want))
    if res.get("started"):
        return "started", None
    if res.get("timeout"):
        return "timeout", "Timeout"
    if res["exit_code"] == 0:
        if want and not outputs_match(want + "\n", res["output"] if res["output"].endswith("\n") else res["output"] + "\n"):
            return "output_mismatch", None
        return "pass", None
    if expects_fail:
        return "pass", "expected_failure_shown_in_guide"
    return "fail", f"exit {res['exit_code']}"


def grade_python(step: dict, res: dict) -> tuple[str, str | None]:
    if res.get("timeout"):
        return "timeout", "Timeout"
    if not res["ok"]:
        exc = step.get("exc")
        if exc and res["exc_type"] and exc.startswith(res["exc_type"]):
            return "pass", "expected_exception_shown_in_guide"
        return "fail", res["exc_type"]
    if step["kind"] == "repl" and not outputs_match(step.get("want", ""), res["output"]):
        return "output_mismatch", None
    return "pass", None


def main_run(spec: dict, attempt: int, out_root: Path) -> dict:
    gid = spec["id"]
    run_dir = out_root / f"{gid}-a{attempt}"
    run_dir.mkdir(parents=True, exist_ok=True)
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    result: dict = {"guide": gid, "attempt": attempt, "started_at": started, "python": sys.version.split()[0],
                    "platform": platform.platform(), "spec": spec, "pages": [], "steps": [], "skipped": [],
                    "install": None, "status": "ok", "notes": []}
    pages_dir = run_dir / "pages"
    pages_dir.mkdir(exist_ok=True)

    def get(url: str, fmt: str, name: str):
        raw = X.fetch(url)
        (pages_dir / name).write_bytes(raw)
        result["pages"].append({"url": url, "sha256": X.sha256(raw), "bytes": len(raw), "file": name})
        return raw.decode("utf-8", "replace")

    # ---- Stage 1/2: fetch and extract
    try:
        all_steps: list[dict] = []
        for i, pg in enumerate(spec["pages"]):
            text = get(pg["url"], pg["format"], f"guide{i}.{pg['format']}")
            blocks = X.md_blocks(text, pg.get("section")) if pg["format"] == "md" else X.html_blocks(text)
            steps, skipped = X.extract_steps(blocks, f"g{i}", spec.get("hints"))
            result["skipped"] += skipped
            all_steps += steps
            result.setdefault("block_counts", {})[f"g{i}"] = len(blocks)
        install_steps: list[dict] = []
        install_texts: list[str] = []
        for i, url in enumerate(spec.get("install_pages", [])):
            try:
                text = get(url, "html", f"install{i}.html")
            except Exception as e:
                result["notes"].append(f"install page not fetched: {e}")
                continue
            install_texts.append(text)
            st, _ = X.extract_steps(X.html_blocks(text), f"i{i}", spec.get("hints"))
            install_steps += st
    except Exception as e:  # fetch failure is an environment problem, never a guide fault
        result["status"] = "fetch_failed"
        result["notes"].append(str(e))
        (run_dir / "result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
        return result

    if not all_steps:
        result["status"] = "extract_failed"
        result["notes"].append("no steps extracted from guide pages")
        (run_dir / "result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
        return result

    # ---- install command: the guide's own, else the install page's, else a declared deviation
    pkg = spec["package"]
    in_guide = X.pick_install(all_steps, pkg)
    pre_install: str | None = None
    if in_guide:
        first_use = next((i for i, st in enumerate(all_steps) if st["kind"] in ("python", "repl")), None)
        at = all_steps.index(in_guide)
        order_issue = first_use is not None and first_use < at
        result["install"] = {"source": "guide", "cmd": in_guide["cmd"], "step": in_guide["id"],
                             "order_issue": order_issue}
        if order_issue:
            # a reader sees the install line on the same page: run it first, but record that the guide
            # shows code before the install instruction (a possible ordering fault, labelled by a human)
            pre_install = in_guide["cmd"]
    else:
        picked = X.pick_install(install_steps, pkg)
        if picked:
            pre_install = picked["cmd"]
            result["install"] = {"source": "install_page", "cmd": pre_install}
        else:
            fb = None
            for t in install_texts + [""]:
                fb = X.install_from_text(X.html_text(t), pkg) if t else None
                if fb:
                    break
            if fb:
                pre_install = fb
                result["install"] = {"source": "install_page_text", "cmd": fb}
            else:
                pre_install = f"pip install {pkg}"
                result["install"] = {"source": "DEVIATION_no_install_command_found", "cmd": pre_install}

    # ---- Stage 3: fresh sandbox = fresh venv in a temp dir, clean HOME
    work = Path(tempfile.mkdtemp(prefix=f"qst-{gid}-"))
    guide_dir = work / "guide"
    guide_dir.mkdir()
    home = work / "home"
    home.mkdir()
    venv = work / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    bindir = venv / ("Scripts" if os.name == "nt" else "bin")
    py = str(bindir / ("python.exe" if os.name == "nt" else "python"))
    env = dict(os.environ)
    env.update({"VIRTUAL_ENV": str(venv), "PATH": str(bindir) + os.pathsep + env.get("PATH", ""),
                "HOME": str(home), "USERPROFILE": str(home), "MPLBACKEND": "Agg", "PLOTLY_RENDERER": "json", "PYTHONUNBUFFERED": "1",
                "PIP_DISABLE_PIP_VERSION_CHECK": "1"})
    env.pop("PYTHONHOME", None)
    long_running = spec.get("hints", {}).get("long_running", [])

    def record(step: dict, status: str, extra: dict) -> None:
        result["steps"].append({"id": step["id"], "kind": step["kind"], "status": status,
                                "src": step.get("src") or step.get("cmd"), "want": trunc(step.get("want", ""), 800),
                                **extra})

    if pre_install:
        r = run_shell(pre_install, str(guide_dir), env, INSTALL_TIMEOUT, [])
        st = "pass" if r["exit_code"] == 0 else "fail"
        record({"id": "install", "kind": "shell", "cmd": pre_install}, st,
               {"exit_code": r["exit_code"], "output": r["output"], "duration": r["duration"],
                "signature": None if st == "pass" else X.error_signature("install", "ExitCode", str(r["exit_code"]))})

    driver = Driver(py, str(guide_dir), env)
    stop_cred = bool(spec.get("stop_at_credentials"))
    cred_hit: str | None = None
    for step in all_steps:
        if stop_cred and cred_hit is None and X.needs_credentials(step, spec.get("credential_markers")):
            cred_hit = step["id"]
            result["credentials_step"] = cred_hit
        if cred_hit is not None:
            record(step, "not_tested", {"note": f"needs credentials from {cred_hit}; never counted as pass or fault"})
            continue
        if step["kind"] == "file":
            p = guide_dir / step["path"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(step["src"], encoding="utf-8")
            record(step, "pass", {"note": f"wrote {step['path']}", "via_hint": step.get("via_hint", False)})
        elif step["kind"] == "shell":
            is_pip = bool(X._PIP.search(step["cmd"]))
            r = run_shell(step["cmd"], str(guide_dir), env, INSTALL_TIMEOUT if is_pip else STEP_TIMEOUT, long_running)
            status, note = grade_shell(step, r)
            sig = None if status in ("pass", "started", "output_mismatch") else X.error_signature(
                step["id"], status, r["output"].strip().splitlines()[-1] if r["output"].strip() else "")
            record(step, status, {"exit_code": r["exit_code"], "output": r["output"], "note": note,
                                  "duration": r["duration"], "signature": sig})
        else:
            mode = "single" if step["kind"] == "repl" else "exec"
            r = driver.run(step["src"], mode, STEP_TIMEOUT)
            status, note = grade_python(step, r)
            sig = None if status in ("pass", "output_mismatch") else X.error_signature(
                step["id"], r.get("exc_type") or "", r.get("exc_msg") or "")
            record(step, status, {"output": trunc(r.get("output", "")), "note": note, "traceback": r.get("tb"),
                                  "signature": sig})
    driver.close()
    fr = subprocess.run([py, "-m", "pip", "freeze"], capture_output=True, text=True, cwd=str(guide_dir), env=env)
    result["pip_freeze"] = fr.stdout.splitlines()
    result["ended_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    (run_dir / "result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(HERE / "guides.json"))
    ap.add_argument("--guide")
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--out", default="results")
    ap.add_argument("--list-matrix", action="store_true")
    a = ap.parse_args()
    guides = json.loads(Path(a.spec).read_text(encoding="utf-8"))["guides"]
    if a.list_matrix:
        print(json.dumps({"include": [{"guide": g["id"], "attempt": n} for g in guides for n in (1, 2)]}))
        return
    spec = next(g for g in guides if g["id"] == a.guide)
    res = main_run(spec, a.attempt, Path(a.out))
    bad = sum(1 for s in res["steps"] if s["status"] in ("fail", "timeout"))
    print(f"{spec['id']} attempt {a.attempt}: status={res['status']} steps={len(res['steps'])} failures={bad}")


if __name__ == "__main__":
    main()
