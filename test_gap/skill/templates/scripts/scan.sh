#!/usr/bin/env sh
set -eu
test-gap scan "${1:-.}" --out-dir "${2:-reports/test-gap-before}"

