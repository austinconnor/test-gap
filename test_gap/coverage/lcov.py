from __future__ import annotations

from pathlib import Path

from .base import FileCoverage


def parse_lcov(path: Path) -> dict[str, FileCoverage]:
    current: FileCoverage | None = None
    result: dict[str, FileCoverage] = {}
    branches_found = branches_hit = 0
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if line.startswith("SF:"):
            if current:
                _finalize(current, branches_found, branches_hit)
                result[current.path] = current
            current = FileCoverage(line[3:].replace("\\", "/"))
            branches_found = branches_hit = 0
        elif current and line.startswith("DA:"):
            pieces = line[3:].split(",")
            number = int(pieces[0])
            hits = int(float(pieces[1]))
            (current.covered_lines if hits > 0 else current.missing_lines).add(number)
        elif current and line.startswith("BRDA:"):
            branches_found += 1
            hit = line.rsplit(",", 1)[-1]
            if hit not in {"-", "0"}:
                branches_hit += 1
        elif current and line.startswith("FNDA:"):
            pass
        elif line == "end_of_record" and current:
            _finalize(current, branches_found, branches_hit)
            result[current.path] = current
            current = None
    if current:
        _finalize(current, branches_found, branches_hit)
        result[current.path] = current
    return result


def _finalize(current: FileCoverage, branches_found: int, branches_hit: int) -> None:
    total = len(current.covered_lines) + len(current.missing_lines)
    current.line_percent = round((len(current.covered_lines) / total) * 100, 2) if total else None
    current.branch_percent = round((branches_hit / branches_found) * 100, 2) if branches_found else None

