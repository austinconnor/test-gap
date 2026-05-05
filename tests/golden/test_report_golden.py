from pathlib import Path

from test_gap.reports.markdown import markdown_report
from test_gap.scan import run_scan


def test_python_parser_markdown_golden_contains(tmp_path):
    result = run_scan(Path("fixtures/python_parser_project"), tmp_path / "out", top=3)
    report = markdown_report(result, top=3)
    expected = Path("tests/golden/python_parser_markdown_contains.txt").read_text(encoding="utf-8").splitlines()
    for needle in expected:
        assert needle in report

