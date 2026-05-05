from __future__ import annotations

from test_gap.models import ScanResult


def sarif_report(result: ScanResult) -> dict:
    results = []
    for finding in result.findings:
        if finding.risk.score < 50:
            continue
        results.append(
            {
                "ruleId": "TG001",
                "level": _level(finding.risk.severity),
                "message": {"text": f"Missing high-value behavior tests: risk {finding.risk.score} for {finding.target.label}"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": finding.target.path},
                            "region": {"startLine": max(1, finding.target.line_start)},
                        }
                    }
                ],
                "properties": {"risk": finding.risk.score, "confidence": finding.risk.confidence},
            }
        )
    return {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "test-gap",
                        "semanticVersion": result.tool_version,
                        "rules": [
                            {
                                "id": "TG001",
                                "name": "High-value missing test gap",
                                "shortDescription": {"text": "Risk-ranked missing or weak tests"},
                                "fullDescription": {"text": "test-gap identifies behavior-focused test gaps using coverage, static risk, public surface, and test evidence."},
                                "help": {"text": "Add behavior-focused tests for the suggested target, then run test-gap compare."},
                            }
                        ],
                    }
                },
                "results": results,
            }
        ],
    }


def _level(severity: str) -> str:
    return {"critical": "error", "high": "error", "medium": "warning", "low": "note"}.get(severity, "none")

