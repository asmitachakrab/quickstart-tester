# Survey result: 3_web_http (2026-12-29, subagent read-only; NOT yet verified by us)

| # | Package | Ruling | Page / reason |
|---|---|---|---|
| 1 | requests | ELIGIBLE | https://requests.readthedocs.io/en/latest/user/quickstart/ (docs release v2.34.2). Install is on a separate page (`python -m pip install requests`). Uses live public URLs (httpbin.org, api.github.com). Contains illustrative snippets that use undefined names or local files (`filename`, `report.xls`, PIL), plus examples against placeholder URLs; these are illustrative, so treat with care |
| 2 | httpx | ELIGIBLE | https://www.python-httpx.org/quickstart/ (no version stated). Install (`pip install httpx`) is on the home page, not the quickstart. Several snippets use `report.xls`, `TOO_LONG` (undefined) and example.com |
| 3 | starlette | ELIGIBLE (assistant ruling) | The agent skipped it because no page is titled quickstart. Its homepage "Introduction" (https://www.starlette.io/) holds install plus a runnable example, which is what the rule means by a getting-started page. Ruled consistently with python-dotenv and tiktoken, where the README or home page was accepted. Recorded here so it is not a post-hoc choice |
| 4 | jinja2 | SKIP (check 1) | Introduction page has only Installation and dependencies, no example. Agent did not open the API page; less certain |
| 5 | uvicorn | ELIGIBLE | https://www.uvicorn.dev/ "Quickstart" section on the home page (www.uvicorn.org did not resolve) |
| 6 | aiohttp | ELIGIBLE but not used | https://docs.aiohttp.org/en/stable/client_quickstart.html. Only 4 are taken in this category; kept as a reserve |

Selected for set R (4): requests, httpx, starlette, uvicorn.
Not used: aiohttp (reserve), fastapi, websockets, lxml, beautifulsoup4, flask (not evaluated).

No credentials skips in this category.

## Caveats
- Summarising fetch tool; httpx code came from the project's raw docs on GitHub master, not the live site. Re-extract from raw sources and save SHA-256 before testing.
- Several requests/httpx/aiohttp blocks are deliberately illustrative (placeholder URLs, `url`/`filename` left undefined, expected traceback demos, timeouts that are meant to fail). Per the labelling protocol these are not faults. The extractor and the human labeller must treat intentional errors and placeholders as such.
- Network access to httpbin.org and github.com is needed; a runner-side failure is ENV_FAULT.
