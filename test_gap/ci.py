from __future__ import annotations

from pathlib import Path

from .scan import run_scan


def run_ci(repo: Path, out_dir: Path, changed: str | None, fail_risk_above: int | None, fail_high_risk_count: int | None, sarif: bool, markdown: bool, json_output: bool) -> tuple[int, str]:
    result = run_scan(repo, out_dir, changed=changed, sarif=sarif, top=10, command="test-gap ci")
    failures: list[str] = []
    if fail_risk_above is not None and any(f.risk.score >= fail_risk_above for f in result.findings):
        failures.append(f"finding risk >= {fail_risk_above}")
    if fail_high_risk_count is not None and result.summary.high_risk_gaps > fail_high_risk_count:
        failures.append(f"high-risk count {result.summary.high_risk_gaps} > {fail_high_risk_count}")
    lines = [
        "test-gap CI summary",
        f"Findings: {result.summary.findings}",
        f"High-risk gaps: {result.summary.high_risk_gaps}",
        f"Max risk: {max([f.risk.score for f in result.findings], default=0)}",
        f"Reports: {out_dir}",
    ]
    if failures:
        lines.append("Threshold failure: " + "; ".join(failures))
        return 1, "\n".join(lines) + "\n"
    lines.append("Thresholds passed")
    return 0, "\n".join(lines) + "\n"

