# M0 labelling protocol (DRAFT, needs builder approval)

## Environment (fixed for all 20 guides; record it)
- Fresh **Linux** environment per guide (WSL2 distro, VM or cloud box; not the Windows host). Record OS image, Python version (pick a widely supported one, not 3.14, and record why), date.
- Fresh virtual environment per guide, nothing else installed. The only allowed prerequisites: a terminal, that Python, creating a venv, and links the guide itself gives.
- Network on, but record any failure that looks like a network problem and rerun it.

## Procedure per guide
1. Save the page (raw HTML or source file) and its SHA-256 hash. Note the library version the guide targets and the latest released version.
2. Follow the guide literally, step by step. Do not use outside knowledge or read the library source. If a step cannot be followed without doing so, that is a candidate fault: note what you did.
3. Record every step result: pass / fail / not tested (and why).
4. Every failure is rerun once in a **second fresh environment**. Same step and same error = reproduced. Different or none = flaky (record both).
5. Classify using the section 7 classes. If two classes are plausible, label `UNSURE`.
6. Where the guide is wrong, write the smallest fix, apply it, and rerun from scratch. Record whether it passed.

## What counts as a genuine fault (for gate G0)
A step where a newcomer following the guide exactly **cannot continue or gets a clearly wrong result**, class `GUIDE_FAULT`, reproduced twice. Not counted: library bugs, environment or network problems, credential needs, style or clarity complaints, and anything only failing on Windows or on an unsupported Python.
A guide that merely prints different output than shown is recorded as `suspected_output_mismatch`, not a fault.

## Columns for `evals/datasets/real_v0.csv`
guide_id, library, category, split, guide_url, content_sha256, fetched_at, os_image, python_version, library_version, latest_version, step_no, step_quote, source_location, command, exit_code, error_excerpt, repro_count_of_2, failure_class, sub_type, fix_text, fix_passed, testable (yes/partial/no), not_tested_reason, ai_contribution_policy_url, notes

## Reporting
Counts as "x of 20" with a Wilson interval, the number of untestable guides, and the number of faults per guide. Gate G0 is reported plainly against "about 3 of 20"; the threshold is not moved.
