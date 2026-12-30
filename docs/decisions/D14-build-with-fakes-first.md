# D14: build all milestones against fakes and recorded responses first

Date: 2026-12-30. Decided by the assistant on the builder's instruction to finish through M7 without waiting at M0.

Choice: every stage that needs a model or Docker is built behind an interface with a fake, tested, and marked "never run for real" in docs/status.md.
Why: no API key, budget or Docker is available on the dev machine; the logic that decides what is a pass, a fault and a Confirmed finding can be tested without them.
Cost: no accuracy or cost numbers exist. G0 remains unresolved and the later gates (G2, G3) are not measured.
How to apply: never quote a rate or cost until a saved result file exists; keep the status page honest.
