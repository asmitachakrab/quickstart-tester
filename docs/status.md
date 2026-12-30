# Status

Date: 2026-12-29
Current milestone: **M0, risk test**. Ran. **Gate G0 is NOT passed** (strict 2 of 20, threshold about 3). Stopped for the builder's decision.

## Round 2 (option A, chosen by the builder 2026-12-30)
Rule and frozen order written before looking: `docs/m0/selection-rule-r2.md`, `docs/m0/candidate-order-r2.md`. Surveyed by read-only agents: `evals/datasets/r2_survey/*.jsonl`. 20 guides in `evals/m0/guides_r2.json` (AI/LLM 5: fastmcp, datasets, claude-agent-sdk, agent-client-protocol, accelerate; data 4: python-pptx, sqlglot, duckdb, xlrd; web 3: aiofiles, gunicorn, tornado; dev/text 4: structlog, sqlparse, markdown, black; sci/visual 4: safetensors, shapely, numba, plotly). Rulings by the assistant: aiofiles eligible (README fragments, consistent with round 1), pexpect not eligible, safetensors GPU example is not a credentials step.
Workflow `.github/workflows/m0_r2.yml` (starts on push of `guides_r2.json`; the round 1 workflow is now manual-only so round 1 results stay frozen). Results will land on branch `m0-results-r2`.
Runner changes for round 2: `not_tested` for credential-gated steps, `PLOTLY_RENDERER=json` for headless runs, interactive-command skip hint.
Known runner limits to remember when labelling: servers started by a step are killed after 8 seconds so a later client step against them will fail (fastmcp); tabbed pages run every tab (gunicorn); optional steps cannot be told apart from required ones.

## Result in one paragraph
20 guides run twice on fresh Linux runners (baseline B0). Strict genuine faults: tokenizers (dead dataset URL) and httpx (documented sequence raises). 6 more are borderline/minor. 12 are clean. Details and caveats: `docs/m0/findings.md`; labels `evals/datasets/real_v0.csv`; per-guide verdicts `evals/datasets/m0_guide_verdicts.csv`; raw results `evals/results/m0/`.
Labels were made by the assistant from logs and page checks, not by a person following each guide; needs a human spot-check.

## Decision needed from the builder
A (recommended): narrow M0 to smaller/newer/fast-moving libraries and AI SDK guides up to the credentials step, rerun with the same rules written first. B: change the value claim to cases where B0 fails and an agent adds value. C: fall back to another idea.

## Done
- Rules, frozen candidate order, pool snapshot (PyPI top downloads 2026-12-01).
- Read-only survey of all five categories: `docs/m0/survey/*.md`. Selection clarifications added to `selection-rule.md`.
- Set R selection: `evals/datasets/set_r_selection.csv` (19 selected, 1 pending).
  - AI/LLM 3: tiktoken, tokenizers, onnxruntime. Data 4 + filler: numpy, pandas, sqlalchemy, pyarrow, **openpyxl (pending survey, the filler per rule)**. Web 4: requests, httpx, starlette, uvicorn. Dev/CLI 4: pydantic, click, pytest, python-dotenv. Sci/ML 4: pillow, scikit-learn, matplotlib, sympy.
- Split by the pre-written hash rule came out 5 dev / 15 held-out. That is just how the hash fell. It is kept as written (changing it now would break the "decide before looking" rule); it means little tuning data in M2/M3 and may need more dev guides later (to be decided with the builder, not silently).
- Credential-gated skips: AI/LLM 6 of 10 walked (openai, mcp, huggingface-hub, anthropic, google-genai, langchain).

## M0 tooling (new, 2026-12-29)
- `evals/m0/extract.py`: fetch (robots.txt respected), HTML/Markdown code-block extraction, step list, skip reasons, install-command pick, error signatures. 12 unit tests pass (`python -m pytest tests/unit`).
- `evals/m0/runner.py`: baseline B0. Fresh venv and clean HOME per run, runs steps literally, records pass / fail / output_mismatch / timeout / started per step. Smoke-tested on a local fixture only (`tests/fixtures/`).
- `evals/m0/guides.json`: the 20 guide specs (URLs from the survey). Dry extraction against the live pages worked for 19 of 20 (matplotlib fetch timed out once, transient).
- `evals/m0/analyze.py`: compares attempt 1 and 2, marks a failure "reproduced" only if the same step fails with the same error signature both times.
- `.github/workflows/m0.yml`: 40 jobs (20 guides x 2), each on a fresh Ubuntu runner with Python 3.12. Results go to branch `m0-results` as `evals/results/m0/**` and `SUMMARY.md`.
- Known B0 limits (by design, a human labels failures): placeholders, undefined names and deliberate error demos show up as failures; a few steps need hints (`main.py` for uvicorn/starlette). Windows-only alternatives and other installers are skipped with a recorded reason. A missing install command is recorded as a declared deviation (`DEVIATION_no_install_command_found`), e.g. tokenizers.
- openpyxl page (tutorial) was chosen by the assistant without a survey; confirm from the fetched page hash.

## Not yet true
- All surveyed text is from a summarising fetch tool, not byte-exact. Nothing here is a result.
- Skips of scipy, fonttools, joblib, jinja2 ("no quickstart page") are not confirmed by us.

## Needs the builder
- Push the new commit (same manual method as before). The push triggers the workflow. When it finishes (about 15 to 40 min), tell me; I read the results from branch `m0-results` with a plain `git fetch` (the repo is public). Also check the Actions tab is enabled for the repo.

## Next steps (in order)
1. Survey openpyxl (the 20th guide). Re-confirm the four "no quickstart" skips.
2. Fetch raw sources of every selected guide with curl, save under `evals/datasets/raw/guides/` with SHA-256.
3. Write each guide's literal step list (by hand, from raw source).
4. Prepare the Actions workflow that runs each guide in two fresh Linux jobs (Python 3.12). Needs the repo from the blocked item.
5. Run, label, write `real_v0.csv`, findings note, and report gate G0 plainly.

## Open decisions
Model and settings (not before M2). API budget (company credit allowed for personal projects per builder). D3 provisional = GitHub Actions.

## Broken
Nothing built yet.
