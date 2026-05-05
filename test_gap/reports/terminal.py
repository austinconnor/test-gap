from __future__ import annotations

from test_gap.models import ScanResult


def terminal_summary(result: ScanResult, top: int = 10, quiet: bool = False) -> str:
    if quiet:
        return f"test-gap: {result.summary.high_risk_gaps} high-risk gaps, {result.summary.findings} findings"
    lines = [
        "test-gap",
        f"Repo: {result.repo.path}",
        f"Languages: {', '.join(result.project.languages) or 'unknown'}",
        f"Coverage: {_coverage_text(result)}",
        f"Source files: {result.summary.source_files}",
        f"Test files: {result.summary.test_files}",
        f"High-risk gaps: {result.summary.high_risk_gaps}",
        "",
        "Top findings:",
    ]
    for i, finding in enumerate(result.findings[:top], 1):
        reasons = ", ".join(finding.evidence.risk_tags or [c.name for c in finding.risk.components[:3]])
        lines.extend([
            f"{i}. {finding.target.label}       risk {finding.risk.score}",
            f"   {reasons}",
            "",
        ])
    return "\n".join(lines).rstrip()


def _coverage_text(result: ScanResult) -> str:
    coverage = result.project.coverage
    if not coverage.get("available"):
        return "not found"
    return "found " + ", ".join(coverage.get("paths", []))

