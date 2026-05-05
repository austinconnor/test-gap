from __future__ import annotations

from test_gap.models import Finding

from .agents import AGENT_HEADERS


def prompt_for_finding(finding: Finding, agent: str = "generic", include_context: bool = False) -> str:
    header = AGENT_HEADERS.get(agent, AGENT_HEADERS["generic"])
    tests = "\n".join(f"{i}. {s.name}\n   Rationale: {s.rationale}\n   Type: {s.type}" for i, s in enumerate(finding.suggested_tests, 1))
    components = "\n".join(f"- {c.name}: {c.points:+d} ({c.evidence})" for c in finding.risk.components)
    validation = "\n".join(f"- `{cmd}`" for cmd in finding.validation_commands)
    context = "\n\nContext instructions:\n- Inspect the target source and nearby tests before editing.\n- Match existing test framework, fixtures, and naming style." if include_context else ""
    return f"""# Test Writing Task

{header}

Target:
- `{finding.target.label}`
- Risk: {finding.risk.score} / 100 ({finding.risk.severity}, confidence {finding.risk.confidence})

Goal:
Add behavior-focused tests that reduce the identified test gap.

Why this target matters:
{components}

Evidence:
- Analyzer: {finding.evidence.analyzer}
- Risk tags: {", ".join(finding.evidence.risk_tags) or "none"}
- Nearby tests: {", ".join(finding.evidence.nearby_tests) or "none matched"}
- Weak-test indicators: {", ".join(finding.evidence.weak_tests) or "none detected"}
- Coverage: line={finding.coverage.line_percent}, branch={finding.coverage.branch_percent}

Suggested tests:
{tests}

Constraints:
- Do not write shallow tests only to increase coverage.
- Prefer observable behavior over private implementation details.
- Match existing test style.
- Keep tests deterministic.
- Add minimal fixtures where needed.
- Run targeted tests first.
- Run the full suite if practical.
- If source behavior is ambiguous, document the ambiguity instead of inventing behavior.
{context}

Validation:
{validation}

Completion criteria:
- Tests pass.
- Targeted behaviors are covered.
- No unrelated production changes unless a real bug is exposed.
- Summarize tests added, behaviors covered, commands run, risk reduction, and remaining gaps.
"""


def combined_prompt(findings: list[Finding], agent: str = "generic", include_context: bool = False, max_tokens: int | None = None) -> str:
    parts = [prompt_for_finding(f, agent, include_context) for f in findings]
    text = "\n\n---\n\n".join(parts)
    if max_tokens and len(text.split()) > max_tokens:
        return " ".join(text.split()[:max_tokens]) + "\n"
    return text

