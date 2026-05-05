from __future__ import annotations

from test_gap.models import AnalysisTarget, CoverageInfo, SuggestedTest

from .templates import DOMAIN_TEMPLATES, GENERIC_TEMPLATES


def suggest_tests(target: AnalysisTarget, coverage: CoverageInfo) -> list[SuggestedTest]:
    suggestions: list[SuggestedTest] = []
    tags = [tag.split(":", 1)[0] for tag in target.risk_tags]
    for tag in tags:
        for name, kind, rationale in DOMAIN_TEMPLATES.get(tag, []):
            suggestions.append(SuggestedTest(name, kind, rationale, f"{tag} risk tag on {target.target.label}", "medium"))
    complexity = target.complexity
    if complexity.get("branches", 0) >= 3:
        suggestions.append(SuggestedTest("each major branch has an observable behavior test", "branch", f"{complexity.get('branches', 0)} branch indicators detected", "complexity analysis", "medium"))
    if complexity.get("raises", 0) or complexity.get("try_except", 0):
        suggestions.append(SuggestedTest("error path raises or returns the documented failure result", "error_path", "error handling indicators detected", "complexity analysis", "medium"))
    if coverage.missing_lines:
        suggestions.append(SuggestedTest("exercise uncovered branch around the first missing lines", "coverage_guided", f"missing lines include {coverage.missing_lines[:5]}", "coverage data", "high"))
    if not suggestions:
        for name, kind, rationale in GENERIC_TEMPLATES:
            suggestions.append(SuggestedTest(name, kind, rationale, "generic behavior template", "low"))
    deduped: list[SuggestedTest] = []
    seen: set[str] = set()
    for item in suggestions:
        if item.name not in seen:
            deduped.append(item)
            seen.add(item.name)
    return deduped[:8]

