# Troubleshooting

No coverage found:
Run the scanner anyway. Use `test-gap doctor .` for suggested coverage commands.

Unsupported language:
test-gap uses the generic fallback and marks confidence lower.

Coverage paths do not map:
Check whether coverage was generated from a different working directory. Prefer repo-relative paths in LCOV or Cobertura XML.

Failing tests:
Run the targeted test command from the finding first, then the broader suite if practical.

Threshold failure in CI:
Open `test-gap.md`, pick the highest-risk changed target, and add behavior-focused tests before relaxing thresholds.

