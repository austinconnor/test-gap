import subprocess
import sys
from pathlib import Path


def run_cli(*args):
    return subprocess.run([sys.executable, "-m", "test_gap", *args], text=True, capture_output=True)


def test_cli_help_and_version():
    assert run_cli("--help").returncode == 0
    version = run_cli("--version")
    assert version.returncode == 0
    assert "test-gap" in version.stdout


def test_cli_scan_prompt_doctor_compare_ci_skill(tmp_path):
    before = tmp_path / "before"
    after = tmp_path / "after"
    scan = run_cli("scan", "fixtures/python_parser_project", "--out-dir", str(before), "--sarif")
    assert scan.returncode == 0, scan.stderr
    assert (before / "test-gap.md").exists()
    prompt = run_cli("prompt", "fixtures/python_parser_project", "--top", "3")
    assert prompt.returncode == 0
    assert "Test Writing Task" in prompt.stdout
    doctor = run_cli("doctor", "fixtures/python_parser_project")
    assert doctor.returncode == 0
    assert "Coverage files" in doctor.stdout
    run_cli("scan", "fixtures/python_parser_project", "--out-dir", str(after))
    compare = run_cli("compare", str(before / "test-gap.json"), str(after / "test-gap.json"))
    assert compare.returncode == 0
    assert "High-risk gaps" in compare.stdout
    ci = run_cli("ci", "fixtures/python_parser_project", "--fail-risk-above", "101", "--out-dir", str(tmp_path / "ci"))
    assert ci.returncode == 0
    skill = run_cli("init-skill", str(tmp_path / "skill"))
    assert skill.returncode == 0
    assert (tmp_path / "skill" / "SKILL.md").exists()

