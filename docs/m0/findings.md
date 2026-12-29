# M0 findings note (2026-12-29)

**Read this first.** These labels were made by the assistant from machine logs and spot checks of the live pages. They were not
made by a person following each guide by hand, as the labelling protocol intends. A human should re-check the two "strict" items and
a sample of the rest before any of this is used outside the project. No finding here has a proven fix (fix not tested).

## What was run
20 guides from the frozen selection rule, each run twice in fresh Ubuntu 24.04 runners (GitHub Actions), Python 3.12, a fresh venv and clean HOME per run. The runner is baseline B0 (copy-paste, no AI). Run 1 was discarded after we found 5 mistakes in our own runner (see `evals/results/m0_run1_superseded/README.md`). Run 2 is the result set: `evals/results/m0/`.

## Counts (x of 20, Wilson 95% interval)
| Definition | Guides | Interval |
|---|---|---|
| **Strict**: main flow fails twice with the same error, class GUIDE_FAULT, not documented in the page, not a placeholder | **2 of 20** (tokenizers, httpx) | 2.8% to 30.1% |
| Strict + borderline (minor or debatable: missing sample file, step order, undefined name, output-only mismatches, missing optional dependency) | 8 of 20 (adds pillow, tiktoken, openpyxl, pandas, sympy, onnxruntime) | 21.9% to 61.3% |
| Clean (run passes, or only deliberate/illustrative failures) | 12 of 20 | |

Of the 12 clean, 8 had no failure at all and 4 (numpy, requests, uvicorn, click) had failures that are deliberate error demos, placeholder names or local files the page cannot supply.

## The strict findings
1. **tokenizers** (quicktour on the main-branch docs). First command `wget https://s3.amazonaws.com/research.metamind.io/wikitext/wikitext-103-raw-v1.zip` fails twice (`Redirection (301) without location`); `curl` confirms the AWS reply is a 301 with no Location. The page also carries its own warning that building, saving and training are not exposed in the rc bindings, so most later steps fail against the released 1.0.1. The page has no install step (declared deviation). Evidence is solid for the dead link; the rest is partly acknowledged by the page.
2. **httpx** (quickstart). The guide reads `r.text` and then sets `r.encoding = 'ISO-8859-1'`; current httpx raises `ValueError: Setting encoding after text has been accessed is not allowed`. Reproduced twice.

## Things that looked like faults and were not (so they were not counted)
- numpy: matplotlib missing. The page says matplotlib must be installed in addition to NumPy.
- onnxruntime: undefined `model`, `test_data` etc. The page says the model code is from other tutorials (documented). Only the undeclared tensorflow install is kept as borderline.
- requests/httpx: `report.xls`, `filename`, placeholder URLs, deliberate 404/timeout demos.
- click, uvicorn: fragments and placeholder module names.
- Run-1 artefacts (e-mail obfuscation in the sqlalchemy page, an editable install in openpyxl) were our own mistakes.

## What B0 cannot see
Prose-only steps, steps whose output differs only in form, code that runs but does the wrong thing, and anything after a credentials step. 6 of the 10 AI/LLM packages walked were skipped for needing a key or account, so the most relevant category for AI roles is mostly outside what this tool can test (decision D11).

## Gate G0 (brief section 20)
G0 says: if fewer than about 3 of 20 guides have a genuine fault, stop and discuss. **Strict count is 2 of 20, which is below the threshold, so G0 is not passed.** Counting the minor and borderline items gives 8 of 20, but those are the kind of faults a maintainer may consider trivial, and they are the weakest part of the evidence. Per the brief, this is reported as it is and the metric is not changed to pass.

What the result does and does not say: very popular libraries mostly have healthy quickstarts; faults that exist are small. It does not show that a newcomer-simulating agent is unnecessary, and it does not show the problem is absent in smaller or newer libraries or in AI SDK guides (which this test excluded).

## Next step options (decision for the builder)
A. Narrow and re-run M0: smaller, newer or fast-moving libraries (for example AI SDK guides run up to the first credentials step, or libraries in the 200 to 1500 rank range), with the same rules written first. Cheap: the runner exists.
B. Keep the idea but change the value claim: fewer, deeper tests where B0 fails and an agent adds value (prose steps, notebooks), accepting that the real-world problem rate is low.
C. Switch to a fallback idea (the brief allows it at G0).
My recommendation is A first, because it costs little and answers the real question.
