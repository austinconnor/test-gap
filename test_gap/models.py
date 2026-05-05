from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "1.0.0"


@dataclass
class RiskComponent:
    name: str
    points: int
    evidence: str


@dataclass
class CoverageInfo:
    line_percent: float | None = None
    branch_percent: float | None = None
    function_percent: float | None = None
    covered_lines: list[int] = field(default_factory=list)
    missing_lines: list[int] = field(default_factory=list)


@dataclass
class Target:
    path: str
    symbol: str | None
    language: str
    kind: str
    line_start: int
    line_end: int

    @property
    def label(self) -> str:
        return f"{self.path}::{self.symbol}" if self.symbol else self.path


@dataclass
class Evidence:
    reasons: list[str] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)
    callers: list[str] = field(default_factory=list)
    nearby_tests: list[str] = field(default_factory=list)
    weak_tests: list[str] = field(default_factory=list)
    changed_recently: bool = False
    risk_tags: list[str] = field(default_factory=list)
    complexity: dict[str, int] = field(default_factory=dict)
    public_entrypoint: bool = False
    analyzer: str = "generic"
    hard_evidence: list[str] = field(default_factory=list)
    heuristic_evidence: list[str] = field(default_factory=list)


@dataclass
class SuggestedTest:
    name: str
    type: str
    rationale: str
    source_evidence: str
    confidence: str = "medium"


@dataclass
class Risk:
    score: int
    severity: str
    confidence: str
    components: list[RiskComponent]


@dataclass
class Finding:
    id: str
    target: Target
    risk: Risk
    coverage: CoverageInfo
    evidence: Evidence
    suggested_tests: list[SuggestedTest]
    validation_commands: list[str]
    agent_prompt_path: str | None = None


@dataclass
class GitInfo:
    available: bool = False
    head: str | None = None
    base_ref: str | None = None
    changed_files: list[str] = field(default_factory=list)
    warning: str | None = None


@dataclass
class RepoInfo:
    path: str
    git: GitInfo


@dataclass
class ProjectInfo:
    languages: list[str] = field(default_factory=list)
    package_managers: list[str] = field(default_factory=list)
    test_frameworks: list[str] = field(default_factory=list)
    coverage: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


@dataclass
class Summary:
    source_files: int = 0
    test_files: int = 0
    findings: int = 0
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    info: int = 0
    high_risk_gaps: int = 0


@dataclass
class ScanResult:
    schema_version: str
    tool_version: str
    generated_at: str
    repo: RepoInfo
    project: ProjectInfo
    summary: Summary
    findings: list[Finding]
    reproduction_command: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DiscoveredProject:
    root: Path
    source_files: list[Path]
    test_files: list[Path]
    config_files: list[Path]
    coverage_files: list[Path]
    languages: list[str]
    package_managers: list[str]
    test_frameworks: list[str]
    warnings: list[str] = field(default_factory=list)


@dataclass
class AnalysisTarget:
    target: Target
    imports: list[str] = field(default_factory=list)
    risk_tags: list[str] = field(default_factory=list)
    complexity: dict[str, int] = field(default_factory=dict)
    public_entrypoint: bool = False
    reasons: list[str] = field(default_factory=list)
    analyzer: str = "generic"


@dataclass
class TestEvidence:
    path: str
    imports: list[str] = field(default_factory=list)
    assertions: int = 0
    snapshots: int = 0
    mocks: int = 0
    skipped: int = 0
    todos: int = 0
    test_names: list[str] = field(default_factory=list)
    weak_indicators: list[str] = field(default_factory=list)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def severity_for(score: int) -> str:
    if score >= 90:
        return "critical"
    if score >= 75:
        return "high"
    if score >= 50:
        return "medium"
    if score >= 25:
        return "low"
    return "info"

