from pathlib import Path

from test_gap.scan import run_scan


def test_scan_scores_parser_and_writes_reports(tmp_path):
    out = tmp_path / "reports"
    result = run_scan(Path("fixtures/python_parser_project"), out, top=3, sarif=True)
    assert result.findings
    assert result.findings[0].risk.score >= 75
    assert (out / "test-gap.md").exists()
    assert (out / "test-gap.json").exists()
    assert (out / "scorecard.json").exists()
    assert (out / "test-gap.sarif").exists()
    assert (out / "agent-prompts" / "combined.md").exists()

