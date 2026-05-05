# Examples

Scan:

```sh
test-gap scan .
```

Prompt:

```sh
test-gap prompt . --top 3 --agent codex
```

Compare:

```sh
test-gap compare reports/test-gap-before/test-gap.json reports/test-gap-after/test-gap.json
```

Example output:

```text
High-risk gaps: 8 -> 4
Mean top-10 risk: 78.4 -> 51.2
Largest reductions:
- src/auth/session.ts::validateSession 96 -> 38
```

