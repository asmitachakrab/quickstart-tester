# M0 round 2 selection rule (written 2026-12-30, before any round-2 guide was opened)

Why a second round: round 1 (20 very popular libraries) gave a strict fault count of 2 of 20, below gate G0. The builder chose option A: test smaller, newer, faster-moving libraries and AI SDK guides up to the first step that needs a key. Round 1 results stay as they are and are reported alongside.

## What stays the same as round 1
Same pool snapshot, same eligibility checks 1, 2 and 4, same "which page is the guide" and "install page" clarifications, same split rule (SHA-256 of the package name, last hex digit 0 to 7 = dev, 8 to f = held-out), same runner (fresh Linux, run twice), same labelling protocol and the strict / borderline definitions in `findings.md`.

## What changes
1. **Pool slice:** PyPI download ranks 250 to 800 only (not in round 1, no giant libraries).
2. **Categories and quotas (20 guides):** AI/LLM and agent SDKs 5, data 4, web/async 3, developer/text tools 4, science/visual 4. AI gets the most because it matters most for the target roles.
3. **Partial testing is allowed.** A guide that needs an account, key or paid service is still eligible if **at least 3 steps run before the first step that needs it**. The first such step and everything after it are recorded `not_tested` (never a fault, never a pass). The runner marks a step as needing credentials by a fixed marker list (`API_KEY`, `api_key=`, `os.environ[...]` for a key, `login(`, `Authorization`), recorded per guide.
4. **Fill:** if a category has fewer eligible guides than its quota, the next unevaluated candidate of the categories in order 1 to 5 is taken, as in round 1.
5. **Frozen order:** `candidate-order-r2.md`. Packages skipped are logged in `evals/datasets/skipped_libraries.csv` (round column `r2`).

## Not allowed
Reordering or dropping candidates after seeing a guide or its result.

## Pre-registered reading of the result
Round 2 is judged on its own 20 and on the combined 40. G0 is re-evaluated on the combined result using the same "strict" definition. If the combined strict count is still below about 3 of 40 genuine faults, the idea is narrowed or replaced per options B or C.
