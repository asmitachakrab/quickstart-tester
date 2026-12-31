"""qst command line (brief 13). Nothing here posts anywhere. Runs on Linux sandboxes; the CLI itself works on Windows."""
from __future__ import annotations

import json
from pathlib import Path

import typer

from qst.config import Config
from qst.fetch.fetcher import Fetcher
from qst.pipeline import run_batch, summary_counts
from qst.report.render import guide_report_json, guide_report_md, results_page_html
from qst.review import queue
from qst.store import Store

app = typer.Typer(no_args_is_help=True, help="Follow a library's getting-started guide in a clean sandbox and report where it breaks.")


def _specs(path: Path, only: list[str] | None) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    g = data["guides"] if isinstance(data, dict) else data
    return [s for s in g if not only or s["id"] in only]


def _sandbox(kind: str):
    if kind == "docker":
        from qst.sandbox.docker import DockerSandbox
        return DockerSandbox
    if kind == "local":
        from qst.sandbox.local import LocalSandbox
        return LocalSandbox
    raise typer.BadParameter("sandbox must be docker or local")


def _client(offline: bool):
    if offline:
        from qst.llm.client import FakeClient
        return FakeClient(lambda r: (_ for _ in ()).throw(RuntimeError("--offline: no model calls allowed")))
    from qst.llm.client import AnthropicClient
    return AnthropicClient()


@app.command()
def run(spec: Path = typer.Argument(..., help="guides JSON file (same format as evals/m0/guides.json)"),
        guide: list[str] = typer.Option(None, "--guide", "-g", help="only these guide ids"),
        sandbox: str = typer.Option("docker", help="docker (isolated) or local (disposable machine only)"),
        home: Path = typer.Option(Path("runs"), help="where records and evidence are stored"),
        offline: bool = typer.Option(False, "--offline", help="literal replay only, no model calls, no classification")):
    """Fetch, extract, replay literally, then (unless --offline) classify, fix and verify."""
    cfg = Config(home=home)
    store = Store(home)
    outs = run_batch(_specs(spec, guide), cfg, store, _client(offline), _sandbox(sandbox), Fetcher(cache_dir=home / "cache"), analyse=not offline)
    for o in outs:
        typer.echo(f"{o.guide_id}: {o.status}" + (f" ({o.error})" if o.error else "") + f", findings={len(o.findings)}")
    typer.echo(json.dumps(summary_counts(outs)))


@app.command()
def report(guide_id: str, home: Path = Path("runs"), fmt: str = typer.Option("md", help="md | json")):
    """Print the stored report for a guide."""
    st = Store(home)
    typer.echo(guide_report_json(st, guide_id) if fmt == "json" else guide_report_md(st, guide_id))


@app.command()
def page(guide_ids: list[str], home: Path = Path("runs"), out: Path = Path("results.html")):
    """Write a static results page."""
    out.write_text(results_page_html(Store(home), guide_ids), encoding="utf-8")
    typer.echo(f"wrote {out}")


@app.command()
def review(guide_ids: list[str], home: Path = Path("runs"), drafts: Path = Path("drafts")):
    """Walk through reproduced/confirmed findings, then write DRAFT files for approved Confirmed ones. Nothing is posted."""
    st = Store(home)
    cfg = Config(home=home)
    for f in queue.pending(st, guide_ids):
        typer.echo(f"\n[{f.confidence.value}] {f.guide_id} {f.step_id} {f.failure_class.value}: {f.cause}\n{f.quote}")
        v = typer.prompt("approve / reject / skip", default="skip")
        if v in ("approve", "reject"):
            try:
                queue.decide(st, f.id, "approved" if v == "approve" else "rejected", typer.prompt("note", default=""))
            except queue.ReviewError as e:
                typer.echo(f"not allowed: {e}")
    for g in guide_ids:
        for p in queue.write_drafts(st, g, drafts, cfg.drafts_per_project_cap):
            typer.echo(f"draft written (not posted): {p}")


@app.command()
def site(out: Path = Path("site"), home: Path = Path("runs"), guide_ids: list[str] = typer.Argument(None),
         demo: bool = typer.Option(False, "--demo", help="build from the offline demo data (clearly labelled)")):
    """Build the static frontend (one HTML file). Open it directly or host it on GitHub Pages."""
    from qst.site.build import build
    repo = Path.cwd()
    if demo:
        from qst.demo import main as demo_main
        home = demo_main(str(out / "_demo_store"))
        guide_ids = ["toylib-demo"]
    typer.echo(f"wrote {build(repo, out, Store(home), guide_ids, demo)}")


@app.command()
def serve_mcp(home: Path = Path("runs")):
    """Read-only MCP server on stdio."""
    from qst.mcp_server.server import main
    main(str(home))


@app.command()
def watch(spec: Path, state: Path = Path("runs/watch-state.json"), digest: Path = Path("runs/watch-digest.md"),
          sandbox: str = "docker", home: Path = Path("runs")):
    """One scheduled pass: literal replay of every guide, then write only what changed since the last pass."""
    from qst.watch.watcher import render_digest, update_state
    cfg, store = Config(home=home), Store(home)
    changes: dict[str, list[str]] = {}
    for s in _specs(spec, None):
        from qst.llm.client import FakeClient
        from qst.pipeline import run_guide
        o = run_guide(s, cfg, store, FakeClient([]), _sandbox(sandbox), Fetcher(cache_dir=home / "cache"), analyse=False)
        if o.run is None:
            changes[s["id"]] = [f"not scored this time: {o.status} {o.error}"]
            continue
        g = store.get_guide(s["id"])
        changes[s["id"]] = update_state(state, s["id"], g.content_hash if g else "", o.run)
    digest.write_text(render_digest(changes), encoding="utf-8")
    typer.echo(f"wrote {digest}")


if __name__ == "__main__":
    app()
