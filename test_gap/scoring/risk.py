from __future__ import annotations

from pathlib import Path

from test_gap.analysis.tests import nearby_tests_for
from test_gap.coverage.mapping import coverage_for_target
from test_gap.models import AnalysisTarget, CoverageInfo, Evidence, Finding, Risk, RiskComponent, TestEvidence, severity_for
from test_gap.suggestions.rules import suggest_tests
from test_gap.utils import stable_id

from .confidence import confidence_for


SEMANTIC_POINTS = {
    "auth": 20,
    "security": 20,
    "payment": 20,
    "parser": 15,
    "validator": 12,
    "database": 12,
    "io": 12,
    "network": 10,
    "crypto": 15,
    "permissions": 15,
    "concurrency": 10,
    "config": 8,
    "serialization": 12,
    "external_process": 12,
}


def score_targets(
    targets: list[AnalysisTarget],
    coverage: dict,
    test_evidence: list[TestEvidence],
    changed_files: list[str],
    package_managers: list[str],
) -> list[Finding]:
    findings: list[Finding] = []
    changed = {p.replace("\\", "/") for p in changed_files}
    for analysis in targets:
        cov = coverage_for_target(analysis.target, coverage)
        nearby = nearby_tests_for(analysis.target.path, test_evidence)
        components: list[RiskComponent] = []
        _coverage_components(cov, analysis, components)
        _complexity_components(analysis, components)
        _semantic_components(analysis, components)
        if analysis.public_entrypoint:
            if any("route" in reason or "handler" in reason for reason in analysis.reasons):
                components.append(RiskComponent("route_or_handler", 15, "route/controller/handler public surface detected"))
            else:
                components.append(RiskComponent("public_entrypoint", 8, "public exported or module-level entrypoint"))
        if not nearby:
            components.append(RiskComponent("no_direct_test", 15, "no nearby or direct test file matched this source target"))
        else:
            weak = sorted({item for test in nearby for item in test.weak_indicators})
            if weak:
                components.append(RiskComponent("weak_nearby_test", 10, "; ".join(weak[:3])))
            good = [test for test in nearby if test.assertions >= 2 and not test.weak_indicators]
            if good:
                components.append(RiskComponent("good_direct_tests", -20, f"{len(good)} nearby test file(s) with assertions"))
        if analysis.target.path in changed:
            components.append(RiskComponent("changed_in_diff", 15, "target changed relative to selected git base/current diff"))
        score = max(0, min(100, sum(c.points for c in components)))
        confidence = confidence_for(analysis, cov, nearby)
        evidence = Evidence(
            reasons=[*analysis.reasons, *[c.evidence for c in components if c.points > 0]][:20],
            imports=analysis.imports[:20],
            callers=[],
            nearby_tests=[t.path for t in nearby],
            weak_tests=sorted({item for test in nearby for item in test.weak_indicators}),
            changed_recently=analysis.target.path in changed,
            risk_tags=analysis.risk_tags,
            complexity=analysis.complexity,
            public_entrypoint=analysis.public_entrypoint,
            analyzer=analysis.analyzer,
            hard_evidence=_hard_evidence(cov, nearby, analysis),
            heuristic_evidence=_heuristic_evidence(cov, nearby, analysis),
        )
        finding = Finding(
            id=stable_id([analysis.target.path, analysis.target.symbol or "", str(analysis.target.line_start)]),
            target=analysis.target,
            risk=Risk(score, severity_for(score), confidence, components),
            coverage=cov,
            evidence=evidence,
            suggested_tests=suggest_tests(analysis, cov),
            validation_commands=_validation_commands(analysis.target.path, package_managers),
        )
        findings.append(finding)
    return sorted(findings, key=lambda f: (-f.risk.score, f.target.path, f.target.symbol or ""))


def _coverage_components(cov: CoverageInfo, analysis: AnalysisTarget, components: list[RiskComponent]) -> None:
    if cov.line_percent is None:
        return
    if cov.line_percent == 0:
        components.append(RiskComponent("zero_line_coverage", 30, "0% line coverage for this target"))
    elif cov.line_percent <= 40:
        components.append(RiskComponent("low_line_coverage", 20, f"{cov.line_percent}% line coverage"))
    elif cov.line_percent <= 70:
        components.append(RiskComponent("partial_line_coverage", 10, f"{cov.line_percent}% line coverage"))
    branchy = analysis.complexity.get("branches", 0) + analysis.complexity.get("try_except", 0)
    if branchy >= 2 and (cov.branch_percent is None or cov.branch_percent == 0):
        components.append(RiskComponent("branch_heavy_low_branch_coverage", 15, "branch-heavy code lacks branch coverage evidence"))


def _complexity_components(analysis: AnalysisTarget, components: list[RiskComponent]) -> None:
    c = analysis.complexity
    if c.get("branches", 0) >= 4:
        components.append(RiskComponent("high_branch_count", 10, f"{c.get('branches', 0)} branch indicators"))
    if c.get("nested_depth", 0) >= 4:
        components.append(RiskComponent("high_nesting", 8, f"nested depth {c.get('nested_depth', 0)}"))
    if c.get("raises", 0) + c.get("try_except", 0) >= 3:
        components.append(RiskComponent("many_error_paths", 8, f"{c.get('raises', 0)} raises and {c.get('try_except', 0)} try/except indicators"))
    if c.get("input_paths", 0) >= 3:
        components.append(RiskComponent("input_dependent_paths", 8, f"{c.get('input_paths', 0)} input-dependent references"))


def _semantic_components(analysis: AnalysisTarget, components: list[RiskComponent]) -> None:
    for tag in analysis.risk_tags:
        base = tag.split(":", 1)[0]
        points = SEMANTIC_POINTS.get(base, 8 if tag.startswith("custom:") else 0)
        if points:
            components.append(RiskComponent(f"{base}_sensitive", points, f"{tag} semantic risk detected from path/name/source terms"))


def _hard_evidence(cov: CoverageInfo, nearby: list[TestEvidence], analysis: AnalysisTarget) -> list[str]:
    items: list[str] = []
    if cov.line_percent is not None:
        items.append(f"coverage line_percent={cov.line_percent}")
    if cov.branch_percent is not None:
        items.append(f"coverage branch_percent={cov.branch_percent}")
    if nearby:
        items.append(f"nearby tests: {', '.join(t.path for t in nearby[:5])}")
    if analysis.analyzer in {"python-ast", "javascript-token"}:
        items.append(f"source parsed by {analysis.analyzer}")
    return items


def _heuristic_evidence(cov: CoverageInfo, nearby: list[TestEvidence], analysis: AnalysisTarget) -> list[str]:
    items = [f"risk tags: {', '.join(analysis.risk_tags)}" if analysis.risk_tags else "no semantic risk tags"]
    if cov.line_percent is None:
        items.append("no coverage data; score relies more on static/test proximity heuristics")
    if not nearby:
        items.append("no direct test match found by path/import/name heuristics")
    return items


def _validation_commands(path: str, package_managers: list[str]) -> list[str]:
    stem = Path(path).stem
    if any(pm in package_managers for pm in ["npm", "pnpm", "yarn", "bun"]) and path.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")):
        runner = "npm" if "npm" in package_managers else package_managers[0]
        return [f"{runner} test -- {stem}", f"{runner} test"]
    if path.endswith(".py"):
        return [f"pytest -q -k {stem}", "pytest -q"]
    return ["run the repository's targeted tests for this path", "run the repository's full test suite if practical"]

