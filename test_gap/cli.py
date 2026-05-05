from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .ci import run_ci
from .compare import compare_reports, format_compare, write_compare
from .doctor import doctor
from .prompts.generator import combined_prompt, prompt_for_finding
from .scan import run_scan
from .skill import export_skill
from .utils import read_json


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "scan":
            return _scan(args)
        if args.command == "prompt":
            return _prompt(args)
        if args.command == "compare":
            return _compare(args)
        if args.command == "explain":
            return _explain(args)
        if args.command == "doctor":
            print(doctor(Path(args.repo)), end="")
            return 0
        if args.command == "ci":
            code, text = run_ci(Path(args.repo), Path(args.out_dir), args.changed, args.fail_risk_above, args.fail_high_risk_count, args.sarif, args.markdown, args.json)
            print(text, end="")
            return code
        if args.command == "init-skill":
            export_skill(Path(args.out_dir), args.agent, args.overwrite)
            print(f"Wrote test-gap skill to {Path(args.out_dir).resolve()}")
            return 0
    except FileNotFoundError as exc:
        print(f"test-gap: {exc}\nSuggested fix: check the path and rerun the command.", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"test-gap: {exc}\nSuggested fix: fix the configuration or input file.", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"test-gap scan failed: {exc}", file=sys.stderr)
        return 3
    parser.print_help()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="test-gap", description="Find and rank high-value missing tests.")
    parser.add_argument("--version", action="version", version=f"test-gap {__version__}")
    sub = parser.add_subparsers(dest="command")

    scan = sub.add_parser("scan", help="Analyze a repo and generate reports.")
    scan.add_argument("repo")
    scan.add_argument("--out-dir", default="reports/test-gap")
    scan.add_argument("--top", type=int, default=10)
    scan.add_argument("--coverage", choices=["auto", "none", "lcov", "coverage-xml"], default="auto")
    scan.add_argument("--coverage-path")
    scan.add_argument("--changed")
    scan.add_argument("--include", action="append", default=[])
    scan.add_argument("--exclude", action="append", default=[])
    scan.add_argument("--language", choices=["auto", "python", "javascript", "typescript", "generic"], default="auto")
    scan.add_argument("--format", choices=["text", "json"], default="text")
    scan.add_argument("--fail-risk-above", type=int)
    scan.add_argument("--fail-high-risk-count", type=int)
    scan.add_argument("--no-prompts", action="store_true")
    scan.add_argument("--sarif", action="store_true")
    scan.add_argument("--quiet", action="store_true")
    scan.add_argument("--verbose", action="store_true")
    scan.add_argument("--debug", action="store_true")

    prompt = sub.add_parser("prompt", help="Generate agent-ready prompts from scan findings.")
    prompt.add_argument("repo")
    prompt.add_argument("--top", type=int, default=5)
    prompt.add_argument("--from-json")
    prompt.add_argument("--out")
    prompt.add_argument("--agent", choices=["generic", "codex", "claude", "cursor", "copilot"], default="generic")
    prompt.add_argument("--target")
    prompt.add_argument("--include-context", action="store_true")
    prompt.add_argument("--max-tokens", type=int)

    compare = sub.add_parser("compare", help="Compare risk before/after test-writing work.")
    compare.add_argument("before_json")
    compare.add_argument("after_json")
    compare.add_argument("--out")
    compare.add_argument("--format", choices=["text", "json", "markdown"], default="text")
    compare.add_argument("--show-resolved", action="store_true")
    compare.add_argument("--show-new", action="store_true")
    compare.add_argument("--show-unchanged", action="store_true")
    compare.add_argument("--top", type=int, default=10)

    explain = sub.add_parser("explain", help="Explain one target's score.")
    explain.add_argument("repo")
    explain.add_argument("target")

    doc = sub.add_parser("doctor", help="Diagnose test-gap setup for a repo.")
    doc.add_argument("repo")

    ci = sub.add_parser("ci", help="Run a CI-oriented scan.")
    ci.add_argument("repo")
    ci.add_argument("--changed")
    ci.add_argument("--fail-risk-above", type=int)
    ci.add_argument("--fail-high-risk-count", type=int)
    ci.add_argument("--out-dir", default="reports/test-gap")
    ci.add_argument("--sarif", action="store_true")
    ci.add_argument("--markdown", action="store_true")
    ci.add_argument("--json", action="store_true")

    skill = sub.add_parser("init-skill", help="Export the test-gap agent skill package.")
    skill.add_argument("out_dir")
    skill.add_argument("--agent", choices=["codex", "generic"], default="generic")
    skill.add_argument("--overwrite", action="store_true")
    return parser


def _scan(args: argparse.Namespace) -> int:
    result = run_scan(
        Path(args.repo),
        Path(args.out_dir),
        top=args.top,
        coverage_mode=args.coverage,
        coverage_path=Path(args.coverage_path) if args.coverage_path else None,
        changed=args.changed,
        include=args.include,
        exclude=args.exclude,
        language=args.language,
        no_prompts=args.no_prompts,
        sarif=args.sarif,
        debug=args.debug,
        command="test-gap scan " + args.repo,
    )
    from .reports.terminal import terminal_summary
    import json

    print(json.dumps(result.to_dict(), indent=2) if args.format == "json" else terminal_summary(result, args.top, args.quiet))
    if args.fail_risk_above is not None and any(f.risk.score >= args.fail_risk_above for f in result.findings):
        return 1
    if args.fail_high_risk_count is not None and result.summary.high_risk_gaps > args.fail_high_risk_count:
        return 1
    return 0


def _prompt(args: argparse.Namespace) -> int:
    if args.from_json:
        data = read_json(Path(args.from_json))
        findings = _findings_from_scan(Path(args.from_json), data)
    else:
        result = run_scan(Path(args.repo), Path("reports/test-gap"), top=args.top, command="test-gap prompt " + args.repo)
        findings = result.findings
    if args.target:
        findings = [f for f in findings if args.target in f.target.label or args.target in f.id]
    findings = findings[: args.top]
    text = combined_prompt(findings, args.agent, args.include_context, args.max_tokens)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    print(text, end="" if text.endswith("\n") else "\n")
    return 0


def _compare(args: argparse.Namespace) -> int:
    data = compare_reports(Path(args.before_json), Path(args.after_json), args.top)
    if args.out:
        write_compare(Path(args.out), data, args.format)
    print(format_compare(data, args.format, args.show_resolved, args.show_new, args.show_unchanged), end="")
    return 0


def _explain(args: argparse.Namespace) -> int:
    result = run_scan(Path(args.repo), Path("reports/test-gap"), top=10, command="test-gap explain " + args.repo + " " + args.target)
    matches = [f for f in result.findings if args.target in f.target.label or args.target == f.id]
    if not matches:
        print(f"No finding matched target: {args.target}", file=sys.stderr)
        return 2
    finding = matches[0]
    print(prompt_for_finding(finding, include_context=True))
    print("\nRisk calculation:")
    for c in finding.risk.components:
        print(f"- {c.name}: {c.points:+d} - {c.evidence}")
    return 0


def _findings_from_scan(path: Path, data: dict):
    from .models import CoverageInfo, Evidence, Finding, Risk, RiskComponent, SuggestedTest, Target

    findings = []
    for item in data.get("findings", []):
        findings.append(
            Finding(
                item["id"],
                Target(**item["target"]),
                Risk(item["risk"]["score"], item["risk"]["severity"], item["risk"]["confidence"], [RiskComponent(**c) for c in item["risk"].get("components", [])]),
                CoverageInfo(**item.get("coverage", {})),
                Evidence(**item.get("evidence", {})),
                [SuggestedTest(**s) for s in item.get("suggested_tests", [])],
                item.get("validation_commands", []),
                item.get("agent_prompt_path"),
            )
        )
    return findings

