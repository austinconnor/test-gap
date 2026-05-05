from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FileCoverage:
    path: str
    line_percent: float | None = None
    branch_percent: float | None = None
    function_percent: float | None = None
    covered_lines: set[int] = field(default_factory=set)
    missing_lines: set[int] = field(default_factory=set)

