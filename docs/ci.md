# CI

Use:

```sh
test-gap ci . --changed origin/main --fail-risk-above 90 --sarif --out-dir reports/test-gap
```

The command writes normal reports and exits nonzero when configured thresholds fail.

