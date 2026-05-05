# CLI Reference

- `test-gap scan <repo>` analyzes source, tests, coverage, and writes reports.
- `test-gap prompt <repo>` prints agent-ready test-writing task packets.
- `test-gap compare <before.json> <after.json>` compares risk before and after test work.
- `test-gap explain <repo> <target>` explains one target in detail.
- `test-gap doctor <repo>` diagnoses setup and coverage hints.
- `test-gap ci <repo>` runs threshold-oriented CI scans.
- `test-gap init-skill <out-dir>` exports this skill package.

Common options:

- `--out-dir PATH`
- `--top N`
- `--changed BASE_REF`
- `--fail-risk-above N`
- `--fail-high-risk-count N`
- `--sarif`

