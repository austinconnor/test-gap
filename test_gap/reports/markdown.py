from __future__ import annotations

from test_gap.models import ScanResult


def markdown_report(result: ScanResult, top: int = 10) -> str:
    p = result.project
    s = result.summary
    lines = [
        "# test-gap Report",
        "",
        "## Summary",
        f"- Repo: `{result.repo.path}`",
        f"- Languages: {', '.join(p.languages) or 'unknown'}",
        f"- Coverage: {'found ' + ', '.join(p.coverage.get('formats', [])) if p.coverage.get('available') else 'not found'}",
        f"- Source files: {s.source_files}",
        f"- Test files: {s.test_files}",
        f"- Findings: {s.findings}",
        f"- High-risk gaps: {s.high_risk_gaps}",
        "",
        "## Project Detection",
        f"- Package managers: {', '.join(p.package_managers) or 'none detected'}",
        f"- Test frameworks: {', '.join(p.test_frameworks) or 'none detected'}",
        f"- Warnings: {', '.join(p.warnings) or 'none'}",
        "",
        "## Coverage Summary",
        f"- Available: {str(p.coverage.get('available', False)).lower()}",
        f"- Paths: {', '.join(p.coverage.get('paths', [])) or 'none'}",
        f"- Formats: {', '.join(p.coverage.get('formats', [])) or 'none'}",
        "",
        "## Top Findings",
    ]
    for i, finding in enumerate(result.findings[:top], 1):
        reasons = ", ".join(finding.evidence.risk_tags or [c.name for c in finding.risk.components[:3]])
        lines.append(f"{i}. `{finding.target.label}` - risk {finding.risk.score} ({finding.risk.severity})")
        lines.append(f"   - {reasons}")
    lines.extend([
        "",
        "## Risk Scoring Explanation",
        "Scores combine coverage, source complexity, semantic risk tags, public surface, test proximity, weak-test indicators, and git change evidence. Coverage is hard evidence when present; static signals and source-to-test proximity are heuristic evidence and lower confidence when coverage is absent.",
        "",
        "## Per-Finding Details",
    ])
    for i, finding in enumerate(result.findings[:top], 1):
        lines.extend([
            "",
            f"### {i}. `{finding.target.label}`",
            "",
            f"Risk: {finding.risk.score} / 100",
            f"Severity: {finding.risk.severity.title()}",
            f"Confidence: {finding.risk.confidence.title()}",
            "",
            "Why this matters:",
        ])
        for component in finding.risk.components:
            lines.append(f"- {component.evidence} ({component.points:+d})")
        lines.extend([
            "",
            "Evidence:",
            f"- Source file: `{finding.target.path}`",
            f"- Existing tests: {', '.join(finding.evidence.nearby_tests) or 'none matched'}",
            f"- Coverage: line {finding.coverage.line_percent}, branch {finding.coverage.branch_percent}",
            f"- Branch indicators: {finding.evidence.complexity.get('branches', 0)}",
            f"- Error indicators: {finding.evidence.complexity.get('raises', 0) + finding.evidence.complexity.get('try_except', 0)}",
            f"- Public entrypoint: {str(finding.evidence.public_entrypoint).lower()}",
            "",
            "Suggested behavior tests:",
        ])
        for n, suggestion in enumerate(finding.suggested_tests, 1):
            lines.append(f"{n}. {suggestion.name}")
        lines.extend([
            "",
            "Suggested validation:",
            *[f"- `{cmd}`" for cmd in finding.validation_commands],
            "",
            f"Agent task: `{finding.agent_prompt_path or 'agent-prompts/combined.md'}`",
        ])
    lines.extend([
        "",
        "## Suggested Agent Workflow",
        "1. Run a before scan.",
        "2. Choose the highest-risk feasible target.",
        "3. Inspect source and nearby tests.",
        "4. Add behavior-focused tests for observable contracts and error paths.",
        "5. Run targeted validation, then broader tests if practical.",
        "6. Run an after scan and compare risk.",
        "",
        "## Validation Commands",
        "- `test-gap scan .`",
        "- `test-gap prompt . --top 3 --agent codex`",
        "- `test-gap compare reports/test-gap-before/test-gap.json reports/test-gap-after/test-gap.json`",
        "",
        "## CI Recommendations",
        "- Use `test-gap ci . --changed origin/main --fail-risk-above 90 --sarif` for PR checks.",
        "- Publish `test-gap.sarif` as a code scanning artifact where supported.",
        "",
        "## Limitations",
        "- JS/TS analysis uses a deterministic token scanner rather than a full compiler.",
        "- Weak-test detection is heuristic and intentionally avoids overclaiming.",
        "- No source code is uploaded; reports avoid full snippets by default.",
        "",
        "## Reproduction Command",
        f"`{result.reproduction_command}`",
        "",
    ])
    return "\n".join(lines)

