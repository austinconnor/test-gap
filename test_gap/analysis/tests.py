from __future__ import annotations

import ast
import re
from pathlib import Path

from test_gap.models import TestEvidence
from test_gap.utils import relpath


ASSERT_RE = re.compile(r"\b(assert|expect|should|toEqual|toBe|assertEqual|assertRaises|pytest\.raises)\b")
SNAPSHOT_RE = re.compile(r"snapshot|toMatchSnapshot", re.I)
MOCK_RE = re.compile(r"\b(mock|patch|monkeypatch|vi\.fn|jest\.fn|sinon)\b")
SKIP_RE = re.compile(r"\b(skip|xfail|todo)\b|it\.skip|describe\.skip|test\.skip", re.I)


def analyze_tests(repo: Path, files: list[Path]) -> list[TestEvidence]:
    evidence: list[TestEvidence] = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        imports = _imports(path, text)
        assertions = len(ASSERT_RE.findall(text))
        snapshots = len(SNAPSHOT_RE.findall(text))
        mocks = len(MOCK_RE.findall(text))
        skipped = len(SKIP_RE.findall(text))
        todos = len(re.findall(r"TODO|pass\s*$|pending\(", text, re.I | re.M))
        names = _test_names(path, text)
        weak: list[str] = []
        if assertions == 0 and snapshots == 0:
            weak.append("no assertions detected")
        if snapshots > 0 and assertions <= snapshots:
            weak.append("snapshot-only or snapshot-dominant test")
        if skipped:
            weak.append("skipped or todo tests detected")
        if assertions == 0 and imports:
            weak.append("module import/smoke-only pattern")
        if mocks >= max(3, assertions * 2):
            weak.append("heavy mocking relative to assertions")
        evidence.append(TestEvidence(relpath(path, repo), imports, assertions, snapshots, mocks, skipped, todos, names, weak))
    return evidence


def _imports(path: Path, text: str) -> list[str]:
    imports: list[str] = []
    if path.suffix == ".py":
        try:
            tree = ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.extend(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom):
                    imports.append(node.module or "")
        except SyntaxError:
            pass
    for match in re.finditer(r"from\s+['\"]([^'\"]+)['\"]|require\(['\"]([^'\"]+)['\"]\)|import\s+.*?\s+from\s+['\"]([^'\"]+)['\"]", text):
        imports.append(next(group for group in match.groups() if group))
    return sorted(set(imports))[:50]


def _test_names(path: Path, text: str) -> list[str]:
    names: list[str] = []
    if path.suffix == ".py":
        names.extend(re.findall(r"def\s+(test_[A-Za-z0-9_]+)\s*\(", text))
    names.extend(re.findall(r"(?:it|test)\(['\"]([^'\"]+)['\"]", text))
    return names[:50]


def nearby_tests_for(source_path: str, tests: list[TestEvidence]) -> list[TestEvidence]:
    source = Path(source_path)
    stem = source.stem.replace(".", "")
    candidates: list[TestEvidence] = []
    for test in tests:
        test_path = Path(test.path)
        text = " ".join([test.path, *test.imports, *test.test_names]).replace(".", "").replace("/", " ").lower()
        if stem.lower() in text or source_path.replace("/", ".").rsplit(".", 1)[0].replace(".", "") in text:
            candidates.append(test)
    return candidates

