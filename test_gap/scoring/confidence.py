from __future__ import annotations

from test_gap.models import AnalysisTarget, CoverageInfo, TestEvidence


def confidence_for(target: AnalysisTarget, coverage: CoverageInfo, nearby_tests: list[TestEvidence]) -> str:
    if target.analyzer == "generic":
        return "low"
    has_cov = coverage.line_percent is not None or coverage.branch_percent is not None
    has_test = bool(nearby_tests)
    if has_cov and has_test:
        return "high"
    if has_cov or len(target.risk_tags) >= 2 or target.public_entrypoint:
        return "medium"
    return "low"

