# Survey result: 2_data (2026-12-29, subagent read-only; NOT yet verified by us)

First 4 in frozen order are eligible. Nothing skipped. openpyxl, networkx, pypdf, xlsxwriter, narwhals, python-docx were not evaluated and stay unused.

| # | Package | Page used | Notes |
|---|---|---|---|
| 1 | numpy | https://numpy.org/doc/stable/user/quickstart.html (v2.5) | Docs name this "NumPy quickstart" first. Install is on a separate page (https://numpy.org/install/, not fetched). About 60 REPL blocks. Uses matplotlib in later examples without an install step; some blocks use `sys.maxsize` without importing sys; the Mandelbrot docstring line looks unindented (agent's reading; unverified). Includes deliberate error demos (marked WRONG) which are NOT faults |
| 2 | pandas | https://pandas.pydata.org/docs/getting_started/intro_tutorials/01_table_oriented.html (pandas 3.1.2 docs); install `pip install pandas` from the getting-started index | Agent's judgement: first tutorial under "Getting started tutorials". "10 minutes to pandas" exists and was not fetched. Alternative page to decide on before freezing |
| 3 | sqlalchemy | https://docs.sqlalchemy.org/en/20/orm/quickstart.html (2.0.59) | Agent's judgement: docs name the "Unified Tutorial" first; the page titled "ORM Quick Start" was used because it is short and runnable. Install is at intro.html (`pip install SQLAlchemy`). In-memory SQLite, no services |
| 4 | pyarrow | https://arrow.apache.org/docs/python/getstarted.html (v27.0.0) | No install commands on the page (separate install page, not fetched). Writes local files (`birthdays.parquet`, `savedir/`) |

## Decisions still open (the rule did not settle them)
- Which page is "the quickstart" for pandas and sqlalchemy. Proposed tie-break, added to the rule before testing: use the page whose title contains "quickstart" or "quick start"; otherwise the first page in the project's own Getting Started navigation. Under it: numpy = quickstart (as used), sqlalchemy = ORM Quick Start (as used), pandas = the first item of "Getting started tutorials" (as used) unless the nav lists "10 minutes to pandas" first.
- Where a page has no install step and links to an install page, the linked install page counts as part of the guide (the newcomer contract allows "the guide's own links").

## Important correction to the agent's note
The agent said that `>>>` and `In [n]:` prompts "are not copy-pasteable, which is itself a finding". **That is not a fault under our protocol.** Interactive prompts are normal documentation style. Handling them is the step extractor's job (brief section 9, stage 2). Only a genuine failure for a newcomer counts. This is how a false alarm starts, so it is recorded here as a warning.

## Caveats
- Fetch tool summarised pages; code is not byte-exact. Email strings in the SQLAlchemy page were obfuscated by the fetch (a fetch artifact, not a guide fault). Re-extract from raw sources with curl and save SHA-256 before testing.
- numpy deliberate-error demos and pyarrow Linux-style paths are expected behaviour, not faults.
