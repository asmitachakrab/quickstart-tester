# Quickstart Tester (`qst`)

Follows a Python library's getting-started guide step by step, as a newcomer would, in a clean sandbox. It records where the guide
breaks, says whether the guide, the library, the environment or the tool is at fault, proposes a fix, and only calls a finding
**Confirmed** when the guide failed twice the same way in fresh sandboxes and the fix passed in a fresh sandbox.

It never posts anywhere. Reports and drafts are files for a human to read.

## Status
Early. Read [docs/status.md](docs/status.md) first: it says plainly what is built, what is tested, and what has never been run.
The first risk test (M0) did **not** pass its gate on popular libraries (2 of 20 strict faults); see [docs/m0/findings.md](docs/m0/findings.md).

## Layout
- `src/qst/` the tool: fetch, extract, replay, agent, classify, diagnose, verify, report, review, eval, watch, mcp_server, guard.
- `evals/m0/` the M0 literal runner and guide specs; `evals/results/` saved results; `evals/datasets/` labels.
- `docs/` brief decisions, M0 rules, threat model, status.

## Try it
```
pip install -e .[dev]
python -m pytest tests -q --ignore=tests/integration
qst run evals/m0/guides_r2.json --guide sqlparse --sandbox local --offline   # ONLY on a disposable machine
```
`--offline` makes no model calls. `--sandbox local` has no isolation (guide code runs on your machine): use Docker, or a throwaway CI runner with `QST_DISPOSABLE_HOST=1`.

## See it
`qst site --demo --out site` builds `site/index.html` (one file; double-click to open): the M0 results table with filters and sorting, and a findings explorer.
Without `--demo` it shows only real saved data. On GitHub, the `pages` workflow publishes the same page once Settings > Pages > Source is set to GitHub Actions.

## Rules the code enforces
Unscored is never a pass. Empty output fails. Model quotes must appear in the logs or the answer is downgraded. Fixes are checked for cheating,
then verified by ordinary code. Fetched text is data, never instructions. Only Confirmed, human-approved findings become drafts.
