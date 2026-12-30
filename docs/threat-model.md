# Threat model (brief section 16)

What we run is untrusted: guide text, command output, and the packages the guide installs. Nothing here is a guarantee. This page
says what each control does and what is NOT yet proven.

| Threat | Control | Tested by | Not yet proven |
|---|---|---|---|
| Prompt injection in guide text or output | All fetched text and output wrapped as `<untrusted_data>`; system prompt says to ignore instructions in data; tripwire scan logs hits; model has no tool that can post or send | `test_agent.py`, `test_core.py` (injection) | Effect on a real model: needs a recorded adversarial set (M5) |
| Malicious package or guide code | Fresh sandbox per run, destroyed after; no host mounts; resource limits; non-root | `test_docker` command-construction tests with a fake runner | Real Docker run (Docker not available on the dev machine) |
| Secret leakage | No secrets in the sandbox; redaction before storage and before any model call; API key read from env at call time only | `test_core.py`, `test_llm.py` | Redaction is pattern-based; it will miss unusual secret formats |
| Data exfiltration | Allow-list egress policy (pure function) and `qst.guard.proxy` with off/report/enforce modes and an audit record on every allow and block | `test_proxy.py` | Proxy has only been tested on loopback, not wired to a real container network |
| Cost runaway | Budget per guide (steps, tool calls, wall time, tokens, cost); hitting one ends as `budget_exceeded`, never as a guide fault | `test_agent.py` | Cost limits stay unset until a price table is supplied; cost is never guessed |
| Fix that cheats | `check_sanity` rejects no-ops, deletion, edits after the failing step, unrelated replacements, dangerous shell; verification is ordinary code on exit codes | `test_diagnose.py` | A subtle semantic cheat that still passes would need a human at review |
| Outbound contact | No tool can post. Drafts are files. Only Confirmed + human-approved findings; per-project cap; duplicate title check | `test_pipeline.py`, `test_cli.py`, `test_mcp.py` | Duplicate check against real issue trackers is manual |
| Robot etiquette | robots.txt, rate limit, generic user agent | `test_fetch` | |
| Employer data | Employer reference documents are never committed (`.gitignore`) | repo review | Depends on the author's discipline |
