---
name: test-gap
description: Use when adding tests, improving coverage, reviewing test quality, or deciding which missing tests matter most. Runs test-gap to identify high-risk testing gaps, writes behavior-focused tests, validates them, and compares before/after risk.
---

# test-gap

Use this skill when a user asks to add tests, improve coverage, find missing tests, review test quality, prepare agent test tasks, reduce testing risk, or when a PR modifies high-risk code without tests.

Do not use it when the user already specified a tiny exact test edit, the task is unrelated debugging, the repo is unavailable, or there is no codebase context.

## Workflow

1. Inspect the repo and identify the test framework.
2. Run `test-gap doctor .` if project setup is uncertain.
3. Run `test-gap scan . --out-dir reports/test-gap-before`.
4. Read the top findings and choose the highest-risk feasible target.
5. Inspect the target source and nearby tests.
6. Write behavior-focused tests for observable contracts, edge cases, and error paths.
7. Run targeted tests first.
8. Run broader tests if practical.
9. Run `test-gap scan . --out-dir reports/test-gap-after`.
10. Run `test-gap compare reports/test-gap-before/test-gap.json reports/test-gap-after/test-gap.json`.
11. Summarize tests added, behaviors covered, commands run, risk reduction, remaining gaps, and ambiguity or blockers.

## Test Quality Rules

- Do not write shallow line-coverage tests.
- Do not add meaningless snapshots.
- Do not add tests that only import modules.
- Avoid excessive mocking of the unit under test.
- Prefer edge and error cases.
- Test observable behavior.
- Preserve existing test style.
- Keep production edits minimal unless a real bug is exposed.

## Commands

- Before scan: `test-gap scan . --out-dir reports/test-gap-before`
- Prompt top gaps: `test-gap prompt . --top 3 --agent {{agent}}`
- After scan: `test-gap scan . --out-dir reports/test-gap-after`
- Compare: `test-gap compare reports/test-gap-before/test-gap.json reports/test-gap-after/test-gap.json`

If the `test-gap` command is missing, prefer the repo-local executable if this repository is the current workspace. If needed, use the project's documented Python environment and run `python -m test_gap`, or ask before installing packages globally.

Read `resources/test-writing-rubric.md`, `resources/risk-scoring.md`, `resources/examples.md`, `resources/cli-reference.md`, and `resources/troubleshooting.md` for details.

