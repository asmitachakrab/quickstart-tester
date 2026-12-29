# D13. Build on Windows, test guides on Linux (provisional, 2026-12-29)

Context: the builder asked to build on Windows and asked why Linux. The laptop is employer-owned (brief rule 11).

Why guide testing is Linux: most users of Python libraries run Linux (servers, CI, containers, cloud notebooks), and a quickstart's `pip install` and shell commands are written with Linux/macOS in mind. A Windows run mixes real guide faults with Windows-only differences (paths, shell syntax, missing wheels), which would inflate or blur the fault count. It also needs one fixed, disposable, known image per run, which Linux containers give most cheaply.

Choice:
- **The tool's own code** (CLI, store, reports, evals) is developed on Windows 11 and must run there. Cross-platform Python only; tests run on Windows.
- **Guide runs** happen in a disposable Linux environment that is not the employer laptop: GitHub Actions runners on the builder's personal GitHub account (D3 option c). Windows can be added later as a second target if wanted; that is a new dataset, not a mix.
- Python for guide runs: **3.12** (wide wheel support). Recorded per run. Not 3.14.

Trade-offs: Actions is free for public repos but slower to iterate and has usage rules to check; no Docker is needed on the laptop.

Would change if: the builder gets a personal machine or cloud box (then option a or b), or Windows users become the target.

Blocker: needs the builder's personal GitHub account (not an employer account) and a decision on the company-provided API credit (see status.md).
