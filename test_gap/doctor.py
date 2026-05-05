from __future__ import annotations

from pathlib import Path

from .config import load_config
from .discovery import discover_project


def doctor(repo: Path) -> str:
    cfg = load_config(repo)
    project = discover_project(repo, cfg)
    lines = [
        "test-gap doctor",
        f"Repo: {repo.resolve()}",
        f"Languages: {', '.join(project.languages) or 'none detected'}",
        f"Package managers: {', '.join(project.package_managers) or 'none detected'}",
        f"Test frameworks: {', '.join(project.test_frameworks) or 'none detected'}",
        f"Source files: {len(project.source_files)}",
        f"Test files: {len(project.test_files)}",
        f"Coverage files: {', '.join(str(p) for p in project.coverage_files) or 'none found'}",
        "",
        "Coverage suggestions:",
    ]
    if "python" in project.languages:
        lines.append("- Python: `pytest --cov --cov-report=xml`")
    if "typescript" in project.languages or "javascript" in project.languages:
        lines.append("- JS/TS: `npm test -- --coverage` or configure LCOV output at `coverage/lcov.info`")
    if not project.coverage_files:
        lines.append("- No coverage found. test-gap can still scan using static and test-proximity signals.")
    lines.append("")
    lines.append("Warnings:")
    lines.extend(f"- {w}" for w in project.warnings)
    if not project.warnings:
        lines.append("- none")
    return "\n".join(lines) + "\n"

