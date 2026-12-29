# Survey result: 4_dev_cli (2026-12-29, subagent read-only; NOT yet verified by us)

Walk in frozen order. First 4 eligible, none skipped, so tenacity, typer, rich, tqdm, ruff and tabulate were not evaluated and stay unused.

| # | Package | Quickstart page | Notes / doubts |
|---|---|---|---|
| 1 | pydantic | https://pydantic.dev/docs/validation/latest/get-started/ (page targets v2.14.4) | Old docs URL redirects here. Unsure this is the page the project names first. Code blocks have no file name or save instruction (candidate "where to save" gap, not yet tested). |
| 2 | click | https://click.palletsprojects.com/en/stable/quickstart/ (8.6.x) | Snippets are fragments that reuse names from earlier blocks. No explicit save-and-run instruction. Rendered page may differ from the raw source the agent read. |
| 3 | pytest | https://docs.pytest.org/en/stable/getting-started.html (shows pytest 9.2.0) | Several blocks fail on purpose (expected). Sample output is Linux-specific. Raw source was from `main`, not the `stable` rendering. |
| 4 | python-dotenv | README "Getting Started", https://github.com/theskumar/python-dotenv | No dedicated quickstart page found; project site not checked. Borderline for the rule. README has no runnable end-to-end example. |

## Caveat
The agent only had a summarising fetch tool, so code blocks are not byte-exact. When each guide is actually run, the literal steps must be taken from the raw source file fetched with `curl`, and its SHA-256 saved. Do not use the survey text as the test input.

## Open check
python-dotenv: confirm whether https://saurabh-kumar.com/python-dotenv/ has a quickstart page; if so use it, if not, decide per the rule whether the README counts (rule step 1 says "linked from its homepage, README or docs", so the README section likely qualifies).
