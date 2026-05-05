from __future__ import annotations

from pathlib import Path

from test_gap.models import CoverageInfo, Target

from .base import FileCoverage
from .cobertura import parse_cobertura
from .lcov import parse_lcov


def collect_coverage(repo: Path, coverage_files: list[Path], mode: str = "auto", explicit: Path | None = None) -> tuple[dict[str, FileCoverage], list[str], list[str]]:
    paths = [explicit] if explicit else coverage_files
    data: dict[str, FileCoverage] = {}
    formats: list[str] = []
    warnings: list[str] = []
    if mode == "none":
        return {}, [], []
    for path in paths:
        if not path or not path.exists():
            continue
        try:
            if path.name == "lcov.info" or mode == "lcov":
                parsed = parse_lcov(path)
                formats.append("lcov")
            elif path.suffix == ".xml" or mode == "coverage-xml":
                parsed = parse_cobertura(path)
                formats.append("coverage-xml")
            else:
                continue
            for key, value in parsed.items():
                data[_normalize(repo, key)] = value
        except Exception as exc:
            warnings.append(f"Coverage file {path} could not be parsed: {exc}")
    return data, sorted(set(formats)), warnings


def coverage_for_target(target: Target, coverage: dict[str, FileCoverage]) -> CoverageInfo:
    cov = coverage.get(_normalize(Path.cwd(), target.path)) or coverage.get(target.path)
    if not cov:
        return CoverageInfo()
    lines = set(range(target.line_start, target.line_end + 1))
    covered = sorted(cov.covered_lines & lines)
    missing = sorted(cov.missing_lines & lines)
    if covered or missing:
        line_percent = round((len(covered) / (len(covered) + len(missing))) * 100, 2) if (covered or missing) else cov.line_percent
    else:
        line_percent = cov.line_percent
    return CoverageInfo(line_percent, cov.branch_percent, cov.function_percent, covered, missing)


def _normalize(repo: Path, value: str) -> str:
    path = Path(value.replace("\\", "/"))
    if path.is_absolute():
        try:
            return path.resolve().relative_to(repo.resolve()).as_posix()
        except Exception:
            return path.as_posix()
    parts = path.parts
    if len(parts) > 1:
        for marker in ("src", "app", "lib", "parser_project"):
            if marker in parts:
                return Path(*parts[parts.index(marker) :]).as_posix()
    return path.as_posix()

