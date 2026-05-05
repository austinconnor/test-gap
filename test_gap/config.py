from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DEFAULT_IGNORES = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "env",
    "dist",
    "build",
    "target",
    ".next",
    ".turbo",
    ".cache",
    "coverage",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
}

SECRET_FILE_NAMES = {".env", ".env.local", ".env.production", "id_rsa", "id_dsa"}


@dataclass
class Config:
    source_roots: list[str] = field(default_factory=list)
    test_roots: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    include: list[str] = field(default_factory=list)
    custom_sensitive_terms: list[str] = field(default_factory=list)
    coverage_lcov: list[str] = field(default_factory=list)
    coverage_xml: list[str] = field(default_factory=list)
    prompt_agent: str = "generic"
    prompt_top: int = 5
    language_python: bool = True
    language_javascript: bool = True
    language_generic: bool = True
    fail_risk_above: int | None = None
    high_risk_threshold: int = 75


def load_config(repo: Path) -> Config:
    path = repo / ".test-gap.yml"
    if not path.exists():
        return Config()
    try:
        return _parse_minimal_yaml(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - defensive detail for CLI
        raise ValueError(f"Invalid .test-gap.yml: {exc}") from exc


def _parse_minimal_yaml(text: str) -> Config:
    """Parse the documented .test-gap.yml subset without adding a dependency."""
    cfg = Config()
    stack: list[str] = []
    last_key: str | None = None
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        while stack and indent <= (len(stack) - 1) * 2:
            stack.pop()
        if line.endswith(":"):
            key = line[:-1].strip()
            if indent == 0:
                stack = [key]
            else:
                stack.append(key)
            last_key = ".".join(stack)
            continue
        if line.startswith("- "):
            value = _clean_scalar(line[2:])
            key = ".".join(stack) if stack else last_key
            _append(cfg, key, value)
            continue
        if ":" in line:
            key, value = line.split(":", 1)
            full = ".".join(stack + [key.strip()]) if stack else key.strip()
            _assign(cfg, full, _clean_scalar(value.strip()))
            last_key = full
    return cfg


def _clean_scalar(value: str) -> Any:
    value = value.strip()
    if value in {"true", "True"}:
        return True
    if value in {"false", "False"}:
        return False
    if value.isdigit():
        return int(value)
    return value.strip("\"'")


def _append(cfg: Config, key: str | None, value: Any) -> None:
    mapping = {
        "source_roots": cfg.source_roots,
        "test_roots": cfg.test_roots,
        "exclude": cfg.exclude,
        "include": cfg.include,
        "risk.custom_sensitive_terms": cfg.custom_sensitive_terms,
        "coverage.lcov": cfg.coverage_lcov,
        "coverage.coverage_xml": cfg.coverage_xml,
    }
    if key in mapping:
        mapping[key].append(str(value))


def _assign(cfg: Config, key: str, value: Any) -> None:
    if key == "prompts.agent":
        cfg.prompt_agent = str(value)
    elif key == "prompts.top":
        cfg.prompt_top = int(value)
    elif key == "language.python":
        cfg.language_python = bool(value)
    elif key in {"language.javascript", "language.typescript"}:
        cfg.language_javascript = bool(value)
    elif key == "language.generic":
        cfg.language_generic = bool(value)
    elif key == "risk.fail_risk_above":
        cfg.fail_risk_above = int(value)
    elif key == "risk.high_risk_threshold":
        cfg.high_risk_threshold = int(value)

