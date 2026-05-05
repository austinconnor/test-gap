---
name: test-gap
description: Use when adding tests, improving coverage, reviewing test quality, or deciding which missing tests matter most. Runs test-gap to identify high-risk testing gaps, writes behavior-focused tests, validates them, and compares before/after risk.
---

# test-gap

Use when adding tests, improving coverage, reviewing test quality, preparing agent test tasks, or reducing testing risk.

Workflow:

1. Run `test-gap doctor .` if setup is uncertain.
2. Run `test-gap scan . --out-dir reports/test-gap-before`.
3. Choose the highest-risk feasible target.
4. Inspect source and existing tests.
5. Write behavior-focused tests.
6. Run targeted tests, then broader tests if practical.
7. Run `test-gap scan . --out-dir reports/test-gap-after`.
8. Run `test-gap compare reports/test-gap-before/test-gap.json reports/test-gap-after/test-gap.json`.
9. Summarize tests added, behaviors covered, risk reduction, remaining gaps, and commands run.

Rules: no shallow coverage farming, no meaningless snapshots, no import-only tests, avoid excessive mocking, prefer observable behavior and error paths, preserve existing style.

