![test-gap banner](assets/banner.png)

`test-gap` is a local-first CLI and reusable agent skill that analyzes a codebase, identifies high-value missing or weak tests, ranks them by behavioral risk, generates concrete test-writing task packets, and verifies whether test-writing work reduced risk.

It is not a normal coverage tool. Coverage tells you what lines ran; test-gap tells you which missing tests matter most, why they matter, and what behaviors should be tested next.

## Installation

```sh
pip install test-gap
```

For local development:

```sh
python -m pip install -e .
```

## Quickstart

```sh
test-gap scan .
test-gap prompt . --top 3 --agent codex
test-gap doctor .
```

Scan writes:

- `reports/test-gap/test-gap.md`
- `reports/test-gap/test-gap.json`
- `reports/test-gap/scorecard.json`
- `reports/test-gap/agent-prompts/combined.md`

## CLI Examples

```sh
test-gap scan .
test-gap scan . --changed origin/main
test-gap scan . --sarif
test-gap prompt . --top 5 --agent codex
test-gap compare reports/before/test-gap.json reports/after/test-gap.json
test-gap ci . --fail-risk-above 90
test-gap init-skill ~/.codex/skills/test-gap
```

## Reports

Markdown reports are designed for PRs and issue comments. JSON reports are schema-versioned and include every score component. SARIF can be emitted for CI/code-scanning workflows.

## Agent Skill Usage

Install directly from this repository while developing:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-codex-skill.ps1 -Overwrite
```

Install from a checked-out copy without the helper:

```powershell
Copy-Item -Recurse -Force skill/test-gap "$env:USERPROFILE\.codex\skills\test-gap"
```

After installing the Python package, export the bundled skill:

```sh
test-gap init-skill ~/.codex/skills/test-gap --agent codex
```

In Codex, you can also invoke the skill explicitly after restart:

```text
$test-gap find missing test areas
```

The skill tells agents to run a before scan, choose the highest-risk feasible target, write behavior-focused tests, run validation, run an after scan, and compare risk.

## CI Usage

```sh
test-gap ci . --changed origin/main --fail-risk-above 90 --sarif --out-dir reports/test-gap
```

## Config File

Optional `.test-gap.yml`:

```yaml
version: 1
source_roots:
  - src
test_roots:
  - tests
exclude:
  - generated
risk:
  fail_risk_above: 90
  custom_sensitive_terms:
    - tenant
coverage:
  lcov:
    - coverage/lcov.info
prompts:
  agent: codex
  top: 5
```

## Scoring

Risk combines coverage, complexity, semantic tags, public entrypoints, direct-test proximity, weak-test indicators, and git change evidence. Scores are explainable and every component appears in JSON.

## Supported Languages

First-class deterministic support:

- Python via `ast`
- JavaScript/TypeScript via a lightweight token scanner with route/export/component detection

Fallback support:

- Go, Rust, Java, C#, Ruby, PHP, Swift, Kotlin, Scala, C, C++

## Coverage Support

Supported formats:

- LCOV
- coverage.py XML / Cobertura XML

Coverage is optional; without it, test-gap still uses source structure, semantic risk, and test proximity.

## Limitations

The JS/TS analyzer intentionally avoids compiler dependencies and does not perform full type resolution. Weak-test detection is heuristic and marked as such. test-gap never uploads source code and avoids including source snippets by default.

## Contributing

Run:

```sh
pytest
test-gap scan fixtures/python_parser_project
```

## Release Status

The package is installable locally, exposes `test-gap`, includes fixtures and tests, and ships a release checklist in `RELEASE_CHECKLIST.md`.

