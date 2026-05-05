from __future__ import annotations

from pathlib import Path

from test_gap.analysis.base import file_target
from test_gap.models import AnalysisTarget


GENERIC_EXT = {".go", ".rs", ".java", ".cs", ".rb", ".php", ".swift", ".kt", ".scala", ".cpp", ".c", ".h"}


def analyze_generic(repo: Path, files: list[Path]) -> list[AnalysisTarget]:
    targets: list[AnalysisTarget] = []
    for path in files:
        if path.suffix.lower() in GENERIC_EXT:
            language = path.suffix.lower().lstrip(".") or "generic"
            targets.append(file_target(repo, path, language, analyzer="generic"))
    return targets

