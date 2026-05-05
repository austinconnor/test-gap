# Risk Scoring

test-gap scores targets from 0 to 100. Components include coverage, complexity, semantic risk, public surface, source-to-test proximity, weak-test indicators, and git change signals.

Severity buckets:

- Critical: 90-100
- High: 75-89
- Medium: 50-74
- Low: 25-49
- Info: 0-24

Confidence is high when coverage and source/test evidence agree, medium when multiple static signals exist, and low when generic fallback or sparse evidence dominates.

Reports separate hard evidence such as coverage and parsed source from heuristic evidence such as path/name risk tags and direct-test matching.

