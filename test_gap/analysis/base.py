from __future__ import annotations

import re
from pathlib import Path

from test_gap.models import AnalysisTarget, Target
from test_gap.utils import relpath


RISK_TERMS = {
    "auth": ["auth", "session", "token", "jwt", "login", "permission", "tenant", "role"],
    "security": ["security", "csrf", "xss", "sanitize", "secret", "password"],
    "payment": ["payment", "billing", "invoice", "tax", "price", "currency", "refund"],
    "parser": ["parse", "parser", "import", "deserialize", "decode", "schema"],
    "validator": ["validate", "validator", "required", "schema", "input"],
    "io": ["file", "path", "read", "write", "delete", "unlink", "open("],
    "database": ["db", "database", "sql", "query", "transaction", "migration"],
    "network": ["http", "fetch", "request", "api", "client", "timeout"],
    "config": ["config", "env", "environment", "setting"],
    "crypto": ["crypto", "hash", "encrypt", "decrypt", "sign"],
    "concurrency": ["async", "thread", "lock", "queue", "race", "schedule"],
    "serialization": ["json", "yaml", "pickle", "serialize", "deserialize"],
    "permissions": ["permission", "acl", "role", "scope"],
    "external_process": ["subprocess", "exec", "spawn", "shell"],
}


def risk_tags_for(path: Path, symbol: str | None, text: str, custom_terms: list[str] | None = None) -> list[str]:
    haystack = f"{path.as_posix()} {symbol or ''} {text[:20000]}".lower()
    tags: set[str] = set()
    for tag, terms in RISK_TERMS.items():
        if any(term in haystack for term in terms):
            tags.add(tag)
    for term in custom_terms or []:
        if term.lower() in haystack:
            tags.add(f"custom:{term.lower()}")
    return sorted(tags)


def file_target(repo: Path, path: Path, language: str, kind: str = "file", analyzer: str = "generic") -> AnalysisTarget:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = max(1, len(text.splitlines()))
    target = Target(relpath(path, repo), None, language, kind, 1, lines)
    complexity = token_complexity(text)
    return AnalysisTarget(target, imports=_imports_from_text(text), risk_tags=risk_tags_for(path, None, text), complexity=complexity, public_entrypoint=False, reasons=["generic file-level fallback"], analyzer=analyzer)


def token_complexity(text: str) -> dict[str, int]:
    return {
        "branches": len(re.findall(r"\b(if|elif|else if|switch|case|match)\b|\?", text)),
        "loops": len(re.findall(r"\b(for|while|forEach|map)\b", text)),
        "try_except": len(re.findall(r"\b(try|catch|except|finally)\b", text)),
        "boolean_ops": len(re.findall(r"&&|\|\||\band\b|\bor\b", text)),
        "returns": len(re.findall(r"\breturn\b", text)),
        "raises": len(re.findall(r"\b(raise|throw)\b", text)),
        "input_paths": len(re.findall(r"\b(args|argv|request|body|params|input|payload|data)\b", text, re.I)),
    }


def _imports_from_text(text: str) -> list[str]:
    imports: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(("import ", "from ", "const ", "require(")) and len(imports) < 30:
            imports.append(stripped[:140])
    return imports

