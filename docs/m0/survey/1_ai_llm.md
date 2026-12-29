# Survey result: 1_ai_llm (2026-12-29, subagent read-only; NOT yet verified by us)

Rulings were made by the assistant by applying `selection-rule.md` as written. The rule was not changed after seeing the results.

| # | Package | Ruling | Reason | Credentials skip |
|---|---|---|---|---|
| 1 | openai | SKIP | README example needs OPENAI_API_KEY | yes |
| 2 | mcp | SKIP | Keyless server steps, but the quickstart needs Claude for Desktop (an app and account) from step 5. Rule check 3 excludes it. Possible partial-test candidate later (steps 1 to 4) | yes (account/app) |
| 3 | huggingface-hub | SKIP | Quick-start needs an account and token from the Authentication section; only Installation and Download are keyless | yes |
| 4 | tiktoken | ELIGIBLE | No dedicated quickstart page, but rule step 1 allows the README. No key | no |
| 5 | tokenizers | ELIGIBLE | https://huggingface.co/docs/tokenizers/main/en/quicktour (default URL redirects to a notice that the page is not in v1.0.1). No pip install step in the page. Needs a dataset download from an S3 URL | no |
| 6 | anthropic | SKIP | needs ANTHROPIC_API_KEY | yes |
| 7 | google-genai | SKIP | needs GEMINI/GOOGLE key or Vertex project | yes |
| 8 | onnxruntime | ELIGIBLE | https://onnxruntime.ai/docs/get-started/with-python.html. Examples not self-contained (use `model`, `device`, `test_data`, `classes` from another tutorial). Page also lists a GPU package, which must not be chosen | no |
| 9 | langchain-core | SKIP | Same project family as langchain (rule check 4); no standalone quickstart | no |
| 10 | langchain | SKIP | Step 3 needs a model provider API key | yes |

Result: **3 eligible** (tiktoken, tokenizers, onnxruntime). Per rule step 5 the missing 1 is filled from the other categories by the same walk.

Credential skips in this category: 6 of the 10 walked (openai, mcp, huggingface-hub, anthropic, google-genai, langchain). This is the number the findings note must report (D11).

## Caveats
- The agent's fetch tool summarises pages, so quoted code is not byte-exact. Re-fetch raw sources with curl and save SHA-256 before testing.
- onnxruntime and tokenizers are weak test subjects as described (non-self-contained; no install step), which makes them likely candidates for genuine faults. They stay in because the rule picks them; the rule does not favour guides that look broken, and neither does this note.
- tokenizers step 24 (`Tokenizer.from_file("bert-base-uncased-vocab.txt", lowercase=True)`) looks inconsistent with that API. Not tested; do not assume it is a fault.
