#!/usr/bin/env sh
set -eu
test-gap compare "${1:-reports/test-gap-before/test-gap.json}" "${2:-reports/test-gap-after/test-gap.json}"

