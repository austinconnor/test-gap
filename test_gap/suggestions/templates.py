DOMAIN_TEMPLATES = {
    "parser": [
        ("empty input is rejected or returns a documented empty result", "edge_case", "parser/importer behavior should be explicit for empty input"),
        ("malformed input reports a useful error without partial state", "error_path", "malformed input branches are common production failures"),
        ("missing required field fails with a stable error", "error_path", "required-field paths should be covered"),
        ("unknown or duplicate field handling is deterministic", "edge_case", "schema drift and duplicates are high-value parser cases"),
    ],
    "validator": [
        ("valid input passes", "contract", "baseline valid behavior anchors the validator contract"),
        ("missing required field fails", "error_path", "required-field failures should be observable"),
        ("wrong type and boundary values fail clearly", "edge_case", "input validation needs boundary coverage"),
        ("extra or nested invalid fields are handled consistently", "edge_case", "nested input is often under-tested"),
    ],
    "auth": [
        ("missing token returns the documented unauthenticated state", "error_path", "missing credential path must be safe"),
        ("malformed token is rejected without leaking secret material", "security", "malformed credential handling is security-sensitive"),
        ("expired or revoked token is rejected", "error_path", "session lifetime rules should be tested"),
        ("insufficient permission is denied for the wrong user or tenant", "permissions", "authorization boundaries are high risk"),
    ],
    "payment": [
        ("zero and negative amounts are handled correctly", "edge_case", "monetary boundary values are high risk"),
        ("decimal rounding and currency mismatch behavior is explicit", "contract", "billing precision mistakes are costly"),
        ("duplicate payment or invoice input is idempotent", "contract", "duplicate financial events need deterministic behavior"),
        ("tax or fee boundary cases match the expected contract", "edge_case", "tax/fee calculations need boundary coverage"),
    ],
    "io": [
        ("missing file or invalid path returns a controlled error", "error_path", "filesystem inputs are failure-prone"),
        ("path traversal or unsafe path is rejected", "security", "file access should not escape intended roots"),
        ("permission error does not leave partial output", "error_path", "write/delete failures need cleanup behavior"),
        ("existing file overwrite behavior is documented by a test", "contract", "overwrite semantics should be explicit"),
    ],
    "network": [
        ("timeout path returns a controlled failure", "error_path", "external calls fail frequently"),
        ("non-200 response is handled without corrupting state", "error_path", "HTTP error handling should be tested"),
        ("malformed response fails safely", "error_path", "external response contracts drift"),
        ("authentication failure or rate limit path is covered", "edge_case", "API boundary failures are common"),
    ],
    "database": [
        ("record-not-found path is handled", "error_path", "missing data branches need coverage"),
        ("duplicate key or invalid relation returns a controlled error", "error_path", "database constraint failures should be deterministic"),
        ("transaction rollback leaves no partial state", "contract", "transaction semantics are high value"),
        ("pagination or concurrent update edge case is covered", "edge_case", "stateful data access has branch risk"),
    ],
    "config": [
        ("missing environment variable uses a documented default or fails clearly", "error_path", "configuration failures break deploys"),
        ("invalid environment variable is rejected", "error_path", "bad config should not silently proceed"),
        ("configuration precedence is deterministic", "contract", "multiple config sources can conflict"),
        ("secret-looking values are redacted in errors/log output", "security", "config failures must not leak secrets"),
    ],
}

GENERIC_TEMPLATES = [
    ("primary successful behavior is covered through the public API", "contract", "public behavior needs a baseline test"),
    ("main error branch returns a controlled result", "error_path", "branch/error indicators suggest untested paths"),
    ("boundary input is handled deterministically", "edge_case", "input-dependent logic benefits from boundary tests"),
]

