"""SQLite for records, plain files for raw evidence (decision D10). Every stage saves its result so a run can resume."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from qst.guard.redact import redact, redact_obj
from qst.models import Deviation, Finding, Guide, Patch, ReplayScript, Run, StepResult, TraceEvent

SCHEMA = """
CREATE TABLE IF NOT EXISTS guides(id TEXT PRIMARY KEY, json TEXT);
CREATE TABLE IF NOT EXISTS scripts(guide_id TEXT, digest TEXT, json TEXT, PRIMARY KEY(guide_id, digest));
CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, guide_id TEXT, mode TEXT, status TEXT, json TEXT);
CREATE TABLE IF NOT EXISTS findings(id TEXT PRIMARY KEY, guide_id TEXT, json TEXT);
CREATE TABLE IF NOT EXISTS patches(id TEXT PRIMARY KEY, finding_id TEXT, json TEXT);
CREATE TABLE IF NOT EXISTS deviations(id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, json TEXT);
CREATE TABLE IF NOT EXISTS trace(id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, time TEXT, stage TEXT, type TEXT, payload TEXT);
CREATE TABLE IF NOT EXISTS checkpoints(run_id TEXT, stage TEXT, json TEXT, PRIMARY KEY(run_id, stage));
"""


class Store:
    def __init__(self, home: Path | str):
        self.home = Path(home)
        self.home.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.home / "qst.sqlite")
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # ---- evidence files
    def evidence_dir(self, run_id: str) -> Path:
        d = self.home / "evidence" / run_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def save_evidence(self, run_id: str, name: str, text: str) -> str:
        p = self.evidence_dir(run_id) / name
        p.write_text(redact(text), encoding="utf-8")
        return str(p)

    # ---- records
    def put_guide(self, g: Guide) -> None:
        self.db.execute("REPLACE INTO guides VALUES(?,?)", (g.id, g.model_dump_json()))
        self.db.commit()

    def get_guide(self, gid: str) -> Guide | None:
        r = self.db.execute("SELECT json FROM guides WHERE id=?", (gid,)).fetchone()
        return Guide.model_validate_json(r[0]) if r else None

    def put_script(self, s: ReplayScript) -> str:
        d = s.digest()
        self.db.execute("REPLACE INTO scripts VALUES(?,?,?)", (s.guide_id, d, s.model_dump_json()))
        self.db.commit()
        return d

    def latest_script(self, gid: str) -> ReplayScript | None:
        r = self.db.execute("SELECT json FROM scripts WHERE guide_id=? ORDER BY rowid DESC LIMIT 1", (gid,)).fetchone()
        return ReplayScript.model_validate_json(r[0]) if r else None

    def put_run(self, r: Run) -> None:
        r = r.model_copy(update={"results": [x.model_copy(update={"output": redact(x.output)}) for x in r.results]})
        self.db.execute("REPLACE INTO runs VALUES(?,?,?,?,?)", (r.id, r.guide_id, r.mode.value, r.status.value, r.model_dump_json()))
        self.db.commit()

    def get_run(self, rid: str) -> Run | None:
        r = self.db.execute("SELECT json FROM runs WHERE id=?", (rid,)).fetchone()
        return Run.model_validate_json(r[0]) if r else None

    def runs_for(self, gid: str) -> list[Run]:
        rows = self.db.execute("SELECT json FROM runs WHERE guide_id=? ORDER BY rowid", (gid,)).fetchall()
        return [Run.model_validate_json(r[0]) for r in rows]

    def put_finding(self, f: Finding) -> None:
        self.db.execute("REPLACE INTO findings VALUES(?,?,?)", (f.id, f.guide_id, f.model_dump_json()))
        self.db.commit()

    def get_finding(self, fid: str) -> Finding | None:
        r = self.db.execute("SELECT json FROM findings WHERE id=?", (fid,)).fetchone()
        return Finding.model_validate_json(r[0]) if r else None

    def findings_for(self, gid: str) -> list[Finding]:
        rows = self.db.execute("SELECT json FROM findings WHERE guide_id=? ORDER BY rowid", (gid,)).fetchall()
        return [Finding.model_validate_json(r[0]) for r in rows]

    def put_patch(self, p: Patch) -> None:
        self.db.execute("REPLACE INTO patches VALUES(?,?,?)", (p.id, p.finding_id, p.model_dump_json()))
        self.db.commit()

    def patches_for(self, fid: str) -> list[Patch]:
        rows = self.db.execute("SELECT json FROM patches WHERE finding_id=? ORDER BY rowid", (fid,)).fetchall()
        return [Patch.model_validate_json(r[0]) for r in rows]

    def add_deviation(self, d: Deviation) -> None:
        self.db.execute("INSERT INTO deviations(run_id,json) VALUES(?,?)", (d.run_id, d.model_dump_json()))
        self.db.commit()

    def deviations_for(self, rid: str) -> list[Deviation]:
        rows = self.db.execute("SELECT json FROM deviations WHERE run_id=? ORDER BY id", (rid,)).fetchall()
        return [Deviation.model_validate_json(r[0]) for r in rows]

    # ---- trace (payloads are redacted before they are stored)
    def add_event(self, e: TraceEvent) -> None:
        self.db.execute("INSERT INTO trace(run_id,time,stage,type,payload) VALUES(?,?,?,?,?)",
                        (e.run_id, e.time, e.stage, e.type, json.dumps(redact_obj(e.payload))))
        self.db.commit()

    def events(self, rid: str) -> list[TraceEvent]:
        rows = self.db.execute("SELECT run_id,time,stage,type,payload FROM trace WHERE run_id=? ORDER BY id", (rid,)).fetchall()
        return [TraceEvent(run_id=a, time=b, stage=c, type=d, payload=json.loads(e)) for a, b, c, d, e in rows]

    # ---- checkpoints for resume
    def checkpoint(self, rid: str, stage: str, data: dict) -> None:
        self.db.execute("REPLACE INTO checkpoints VALUES(?,?,?)", (rid, stage, json.dumps(data)))
        self.db.commit()

    def get_checkpoint(self, rid: str, stage: str) -> dict | None:
        r = self.db.execute("SELECT json FROM checkpoints WHERE run_id=? AND stage=?", (rid, stage)).fetchone()
        return json.loads(r[0]) if r else None
