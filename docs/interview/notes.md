# Interview notes (answers left blank for the author to write)

Questions about what was built. Answer in your own words; these are practice, not a script.

## M0 (risk test)
1. Why were the guides picked by a rule written before looking at any guide?
2. What does "fails twice the same way" protect against, and what does it not protect against?
3. G0 failed on popular libraries. What did you do, and why is that not "moving the goalposts"?
4. Why is a failed step not automatically a guide fault? Give two examples from the findings.
5. Why are counts reported as "x of N" with an interval?

## M1 to M4 (build)
1. Why does the verifier use exit codes and not a model's opinion?
2. What stops a "fix" from passing by deleting or neutering the failing step?
3. What happens when the model's quoted evidence is not in the logs?
4. Why is there no agent framework?
5. What can the MCP server do, and what can't it do, on purpose?

## M5 to M7 (eval, deploy)
1. What are baselines B0, B1, B2 for?
2. What is still unproven (see docs/threat-model.md and docs/status.md)?
3. How would you know the tool regressed after a prompt change?
4. Why is the weekly watch job report-only?
5. What would you measure first with a real API budget?
