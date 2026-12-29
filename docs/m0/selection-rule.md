# M0 selection rule for set R (DRAFT, needs builder approval)

Written before any guide is opened, so the choice cannot depend on whether a guide looks broken.

## Procedure
1. **Pool.** The public list of most-downloaded PyPI packages (30-day downloads). Record the source URL and the date fetched in `evals/datasets/selection_log.md`. Check the source's terms first.
2. **Categories** (chosen by the assistant on the builder's delegation; the frozen order is in `candidate-order.md`): (1) AI/LLM SDKs and agent frameworks, (2) data and dataframes, (3) web frameworks and HTTP, (4) CLI, packaging and developer tools, (5) ML and scientific.
3. **Per category**, walk the pool from the top in download order. For each package, in order, check only these facts, without running anything:
   - It has a public getting-started or quickstart page linked from its homepage, README or docs.
   - It is a library a user installs with `pip` (not a service, plugin or typing stub).
   - The quickstart needs no account, API key, payment, GPU, cloud resource or hardware.
   - Only one package per project family (the top one of the family).
4. A package that fails a check is **skipped and logged** in `evals/datasets/skipped_libraries.csv` with the reason. Skips for "needs credentials" are counted separately, because they limit the project's reach (D11).
5. Take the first **4 eligible packages per category** = 20 guides. If a category has fewer than 4 within the top 200 of the pool, record that and fill from the other categories by the same walk.
6. The **quickstart page** is the page the library's own docs name as the first thing to read. If there are several (for example "Installation" and "Quickstart"), use the one titled quickstart, getting started or tutorial; record the URL and content hash.
7. **Split.** Assign dev or held-out by SHA-256 of the package name, before testing: last hex digit 0 to 7 = dev, 8 to f = held-out. Held-out guides are only used for reported results later.

## Clarifications added 2026-12-29 after the survey, before any guide was run
These settle questions the rule left open. They were applied the same way to every package.
- **Which page is the guide.** The page titled quickstart / quick start; otherwise the first page in the project's own Getting Started navigation; otherwise the README or docs home section that contains install plus a runnable example. (This is why tiktoken, python-dotenv, starlette and uvicorn qualify.)
- **Install page.** If the guide links a separate install page, that page counts as part of the guide (the newcomer contract allows the guide's own links).
- **Filler.** When a category has fewer than 4 eligible, take the next unevaluated candidate in the frozen order of categories 2, 3, 4, 5 (data first) until 20 are reached.
- **Credentials and apps.** A guide that needs an account, key, or a separate desktop app from some step on is skipped by check 3 (mcp, huggingface-hub). Partial testing of such guides is a possible later extension, not part of M0.
- **Not confirmed skips.** Skips for "no quickstart page" (scipy, fonttools, joblib, jinja2) are re-confirmed by reading the docs front page directly before the list is final.

## Not allowed
- Choosing, reordering or dropping a package after seeing its guide or its result.
- Replacing a package with one that "looks more likely to be broken".

## Known limit to state in the findings note
Excluding credential-gated guides probably removes many AI SDK quickstarts. The note must report how many popular AI SDKs were skipped for that reason.
