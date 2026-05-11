from pathlib import Path

from test_gap.compare import compare_reports
from test_gap.scan import run_scan
from test_gap.skill import export_skill


def test_compare_and_skill_export(tmp_path):
    before = tmp_path / "before"
    after = tmp_path / "after"
    run_scan(Path("fixtures/python_parser_project"), before)
    run_scan(Path("fixtures/python_parser_project"), after)
    comparison = compare_reports(before / "test-gap.json", after / "test-gap.json")
    assert comparison["before_high_risk_gaps"] == comparison["after_high_risk_gaps"]
    skill = tmp_path / "skill"
    export_skill(skill)
    assert (skill / "SKILL.md").exists()
    assert (skill / "agents" / "openai.yaml").exists()
    assert (skill / "resources" / "cli-reference.md").exists()

