# Status

Date: 2026-12-30

## One-paragraph state
All eight milestones' code now exists (M1 to M7 scope), built against fakes and recorded responses. **M0 is still not closed:** round 1 (20 popular guides) failed gate G0 (strict 2 of 20); round 2 (20 smaller/newer guides, chosen by a rule written first) is prepared but **has not run**, because the commit with `guides_r2.json` has not been pushed. The product has **never been run against a real model or a real Docker sandbox**. No cost, accuracy or G2/G3 number exists yet; those stay `<PLACEHOLDER>` until a saved run exists under `runs/` or `evals/results/`.

## What exists and is tested (88 unit tests + 1 slow integration test)
| Area | Where | State |
|---|---|---|
| Models, config, SQLite store, trace | `src/qst/{models,config,store}.py`, `trace/` | tested |
| Guards: redaction, injection tripwire, allow-list policy, budgets, egress proxy (off/report/enforce + audit) | `src/qst/guard/` | tested; proxy only on loopback |
| Fetch (robots, rate limit, cache) and extraction (HTML/MD blocks, coverage check, install pick) | `fetch/`, `extract/` | tested |
| Sandboxes: Local (refuses unless disposable), Docker (command construction only) | `sandbox/` | Docker never run for real |
| Literal replay (B0) with session driver, signatures | `replay/` | tested incl. real local run |
| Verifier: fails twice + patched passes, confidence labels | `verify/` | tested |
| LLM layer: fake / recording / replay / Anthropic over stdlib, JSON retry-once | `llm/` | tested; no real call made |
| Newcomer agent (7 tools, deviation ledger, budget) | `agent/` | tested with scripted model |
| Classifier with rules + evidence check; fixer with sanity checks; lookups | `classify/`, `diagnose/` | tested |
| Pipeline with per-guide isolation; reports md/json/html; review queue; drafts | `pipeline.py`, `report/`, `review/` | tested |
| Eval: mutators (set P), metrics with Wilson CI, baselines B0/B1/B2/tool, gate report | `eval/` | tested with fakes |
| CLI, watch mode, read-only MCP server, Dockerfile, weekly watch workflow, reusable action | `cli.py`, `watch/`, `mcp_server/`, `Dockerfile`, `.github/workflows/watch.yml`, `action/` | tested where code; workflows never run |
| Threat model | `docs/threat-model.md` | written, with "not yet proven" column |

## Not done / not proven
- G0 unresolved. Round 2 needs a push by the builder (`git push -u https://asmitachakrab@github.com/asmitachakrab/quickstart-tester.git main`), then labelling.
- No real model call. Model name and prices must be set (`QST_MODEL`, price fields) from the provider's current pages; cost is never guessed.
- No real Docker run; egress proxy not wired to a container network.
- Set P/C datasets not built from real guides; no G2/G3 measurement; no stability runs.
- Round-1 labels were made by the assistant, not by a person following each guide.
- The watch workflow and reusable action have not been run on GitHub.
- Write-up, README polish and a demo recording (M7) are not done.

## Needs the builder
1. Push (same method as before) to start round 2. Token needs Contents + Workflows read/write.
2. Later, for real model runs: an API key in the environment of whoever runs it, and a budget. Never paste a key into chat or files.
