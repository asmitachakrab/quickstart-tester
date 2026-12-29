# Status

Date: 2026-12-29
Current milestone: **M0, risk test (no product code)**
State: guide selection done except 1 package; no guide has been run yet. Blocked on a Linux runner (GitHub Actions) setup.

## Done
- Rules, frozen candidate order, pool snapshot (PyPI top downloads 2026-12-01).
- Read-only survey of all five categories: `docs/m0/survey/*.md`. Selection clarifications added to `selection-rule.md`.
- Set R selection: `evals/datasets/set_r_selection.csv` (19 selected, 1 pending).
  - AI/LLM 3: tiktoken, tokenizers, onnxruntime. Data 4 + filler: numpy, pandas, sqlalchemy, pyarrow, **openpyxl (pending survey, the filler per rule)**. Web 4: requests, httpx, starlette, uvicorn. Dev/CLI 4: pydantic, click, pytest, python-dotenv. Sci/ML 4: pillow, scikit-learn, matplotlib, sympy.
- Split by the pre-written hash rule came out 5 dev / 15 held-out. That is just how the hash fell. It is kept as written (changing it now would break the "decide before looking" rule); it means little tuning data in M2/M3 and may need more dev guides later (to be decided with the builder, not silently).
- Credential-gated skips: AI/LLM 6 of 10 walked (openai, mcp, huggingface-hub, anthropic, google-genai, langchain).

## Not yet true
- All surveyed text is from a summarising fetch tool, not byte-exact. Nothing here is a result.
- Skips of scipy, fonttools, joblib, jinja2 ("no quickstart page") are not confirmed by us.

## Blocked / needs the builder
- Linux runner: `gh` CLI is not installed and not logged in. To run guides on GitHub Actions the builder must create a **personal** GitHub repo (user `asmitachakrab`) and give me a way to push to it (install GitHub CLI and run `gh auth login`, or create an empty repo and tell me its URL, then I'll prepare the files for you to push). I will not push or create anything online without a clear go-ahead for that step.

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
