from __future__ import annotations

from pathlib import Path

from . import __version__
from .analysis import analyze_generic, analyze_javascript, analyze_python, analyze_tests
from .config import Config, load_config
from .coverage import collect_coverage
from .discovery import discover_project
from .git import inspect_git
from .models import ProjectInfo, RepoInfo, ScanResult, Summary, now_iso
from .prompts.generator import combined_prompt, prompt_for_finding
from .reports.json_report import write_json_report
from .reports.markdown import markdown_report
from .reports.sarif import sarif_report
from .scoring import score_targets
from .utils import write_json


def run_scan(
    repo: Path,
    out_dir: Path,
    *,
    top: int = 10,
    coverage_mode: str = "auto",
    coverage_path: Path | None = None,
    changed: str | None = None,
    include: list[str] | None = None,
    exclude: list[str] | None = None,
    language: str = "auto",
    no_prompts: bool = False,
    sarif: bool = False,
    debug: bool = False,
    command: str = "test-gap scan .",
) -> ScanResult:
    repo = repo.resolve()
    cfg = load_config(repo)
    project = discover_project(repo, cfg, include, exclude)
    git = inspect_git(repo, changed)
    coverage_data, formats, coverage_warnings = collect_coverage(repo, project.coverage_files, coverage_mode, coverage_path)
    test_ev = analyze_tests(repo, project.test_files)
    targets = []
    if language in {"auto", "python"}:
        targets.extend(analyze_python(repo, project.source_files, cfg.custom_sensitive_terms))
    if language in {"auto", "javascript", "typescript"}:
        targets.extend(analyze_javascript(repo, project.source_files, cfg.custom_sensitive_terms))
    if language in {"auto", "generic"}:
        targets.extend(analyze_generic(repo, project.source_files))
    findings = score_targets(targets, coverage_data, test_ev, git.changed_files, project.package_managers)
    summary = _summary(len(project.source_files), len(project.test_files), findings)
    project_info = ProjectInfo(
        languages=project.languages,
        package_managers=project.package_managers,
        test_frameworks=project.test_frameworks,
        coverage={
            "available": bool(coverage_data),
            "formats": formats,
            "paths": [str(p) for p in project.coverage_files],
            "warnings": coverage_warnings,
        },
        warnings=[*project.warnings, *coverage_warnings, *([git.warning] if git.warning else [])],
    )
    result = ScanResult(
        "1.0.0",
        __version__,
        now_iso(),
        RepoInfo(str(repo), git),
        project_info,
        summary,
        findings,
        command,
    )
    write_reports(out_dir, result, top=top, prompts=not no_prompts, sarif=sarif, debug=debug)
    return result


def write_reports(out_dir: Path, result: ScanResult, *, top: int, prompts: bool, sarif: bool, debug: bool) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    if prompts:
        prompt_dir = out_dir / "agent-prompts"
        prompt_dir.mkdir(parents=True, exist_ok=True)
        for i, finding in enumerate(result.findings[:top], 1):
            rel = f"agent-prompts/top-{i:02d}.md"
            finding.agent_prompt_path = rel
            (out_dir / rel).write_text(prompt_for_finding(finding), encoding="utf-8")
        (prompt_dir / "combined.md").write_text(combined_prompt(result.findings[:top]), encoding="utf-8")
    (out_dir / "test-gap.md").write_text(markdown_report(result, top), encoding="utf-8")
    write_json_report(out_dir / "test-gap.json", result)
    write_json(out_dir / "scorecard.json", _scorecard(result))
    if sarif:
        write_json(out_dir / "test-gap.sarif", sarif_report(result))
    if debug:
        debug_dir = out_dir / "debug"
        debug_dir.mkdir(parents=True, exist_ok=True)
        write_json(debug_dir / "targets.json", [f.target.__dict__ for f in result.findings])


def _summary(source_count: int, test_count: int, findings: list) -> Summary:
    s = Summary(source_files=source_count, test_files=test_count, findings=len(findings))
    for finding in findings:
        setattr(s, finding.risk.severity, getattr(s, finding.risk.severity) + 1)
    s.high_risk_gaps = s.critical + s.high
    return s


def _scorecard(result: ScanResult) -> dict:
    top10 = result.findings[:10]
    return {
        "schema_version": result.schema_version,
        "generated_at": result.generated_at,
        "high_risk_gaps": result.summary.high_risk_gaps,
        "findings": result.summary.findings,
        "mean_top_10_risk": round(sum(f.risk.score for f in top10) / len(top10), 2) if top10 else 0,
        "max_risk": max([f.risk.score for f in result.findings], default=0),
        "coverage_available": result.project.coverage.get("available", False),
    }

