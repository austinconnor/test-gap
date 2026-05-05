# Test-Writing Rubric

Good tests cover observable behavior, stable public contracts, edge cases, and error paths. They use realistic inputs, assert outcomes that matter to users or callers, and fit the repository's existing test style.

Bad tests only import a module, assert implementation details without a behavioral reason, snapshot everything, mock the unit under test into irrelevance, or exercise lines without checking meaningful outcomes.

Domain examples:

- Parser: empty input, malformed input, missing fields, duplicate fields, invalid encoding.
- Auth: missing token, malformed token, expired token, revoked token, wrong tenant, insufficient permission.
- Payment: rounding, negative amounts, currency mismatch, duplicate payment, tax boundaries.
- Filesystem: missing file, path traversal, permission errors, overwrite behavior.
- Network: timeout, non-200 response, malformed response, rate limits.

