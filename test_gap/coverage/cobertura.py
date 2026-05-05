from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from .base import FileCoverage


def parse_cobertura(path: Path) -> dict[str, FileCoverage]:
    root = ET.fromstring(path.read_text(encoding="utf-8", errors="ignore"))
    result: dict[str, FileCoverage] = {}
    for cls in root.findall(".//class"):
        filename = cls.attrib.get("filename")
        if not filename:
            continue
        cov = FileCoverage(filename.replace("\\", "/"))
        branches_found = branches_hit = 0
        for line in cls.findall(".//line"):
            number = int(line.attrib.get("number", "0"))
            hits = int(float(line.attrib.get("hits", "0")))
            (cov.covered_lines if hits else cov.missing_lines).add(number)
            if line.attrib.get("branch", "false") == "true":
                cond = line.attrib.get("condition-coverage", "")
                if "(" in cond and "/" in cond:
                    inside = cond.split("(", 1)[1].split(")", 1)[0]
                    hit, total = inside.split("/", 1)
                    branches_hit += int(hit)
                    branches_found += int(total)
        total_lines = len(cov.covered_lines) + len(cov.missing_lines)
        cov.line_percent = round((len(cov.covered_lines) / total_lines) * 100, 2) if total_lines else _rate(cls.attrib.get("line-rate"))
        cov.branch_percent = round((branches_hit / branches_found) * 100, 2) if branches_found else _rate(cls.attrib.get("branch-rate"))
        result[cov.path] = cov
    return result


def _rate(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        return round(float(value) * 100, 2)
    except ValueError:
        return None

