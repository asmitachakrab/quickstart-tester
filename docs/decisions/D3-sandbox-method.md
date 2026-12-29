# D3. Sandbox method (OPEN)

Status: **open, the builder must choose.** Not needed for M0 if M0 guides are followed by hand in a disposable Linux environment.

Options: (a) Docker on a personal dev machine; (b) containers on a disposable cloud machine using AWS credit; (c) GitHub Actions runners; (d) plain venv, no isolation.

Recommendation: (b), or (a) on a personal machine. (d) only for the hand-run M0 test on well-known libraries, never for automated runs.

Facts to settle first: is this laptop employer-owned (then no Docker or untrusted code on it)? Docker is not installed. Windows is not the target platform (Linux only), so Windows venv results do not count as faults.

Hardest interview question: "How do you know the sandbox is safe?" Answer comes from the threat model, its controls, tests that attack them, and an honest list of what is not covered (written in M1).
