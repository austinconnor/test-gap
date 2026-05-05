from pathlib import Path

from test_gap.config import Config
from test_gap.discovery import discover_project


def test_discovery_detects_python_fixture():
    project = discover_project(Path("fixtures/python_parser_project"), Config())
    assert "python" in project.languages
    assert any(p.name == "parser.py" for p in project.source_files)
    assert any(p.name == "test_parser_smoke.py" for p in project.test_files)
    assert any(p.name == "coverage.xml" for p in project.coverage_files)

