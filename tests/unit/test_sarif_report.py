from types import SimpleNamespace

from test_gap.reports.sarif import sarif_report


def _finding(path: str, score: int, severity: str, *, line_start: int = 7) -> SimpleNamespace:
    return SimpleNamespace(
        target=SimpleNamespace(path=path, label=f"{path}::parse_config", line_start=line_start),
        risk=SimpleNamespace(score=score, severity=severity, confidence="high"),
    )


def _scan_result(findings: list[SimpleNamespace]) -> SimpleNamespace:
    return SimpleNamespace(tool_version="9.8.7", findings=findings)


def test_sarif_report_emits_only_medium_and_higher_results():
    result = _scan_result(
        [
            _finding("src/high_risk.py", 90, "critical"),
            _finding("src/medium_risk.py", 50, "medium"),
            _finding("src/low_risk.py", 49, "low"),
        ]
    )

    report = sarif_report(result)

    sarif_results = report["runs"][0]["results"]
    assert [item["locations"][0]["physicalLocation"]["artifactLocation"]["uri"] for item in sarif_results] == [
        "src/high_risk.py",
        "src/medium_risk.py",
    ]
    assert [item["level"] for item in sarif_results] == ["error", "warning"]
    assert [item["properties"]["risk"] for item in sarif_results] == [90, 50]


def test_sarif_report_includes_tool_metadata_and_safe_start_line():
    result = _scan_result([_finding("src/parser.py", 75, "high", line_start=0)])

    report = sarif_report(result)

    driver = report["runs"][0]["tool"]["driver"]
    location = report["runs"][0]["results"][0]["locations"][0]["physicalLocation"]
    assert report["version"] == "2.1.0"
    assert driver["name"] == "test-gap"
    assert driver["semanticVersion"] == "9.8.7"
    assert driver["rules"][0]["id"] == "TG001"
    assert location["region"]["startLine"] == 1
