from __future__ import annotations

import re
from pathlib import Path

from test_gap.analysis.base import risk_tags_for, token_complexity
from test_gap.models import AnalysisTarget, Target
from test_gap.utils import relpath


JS_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}


PATTERNS = [
    ("function", re.compile(r"export\s+(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(")),
    ("function", re.compile(r"(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(")),
    ("class", re.compile(r"export\s+class\s+([A-Za-z_$][\w$]*)")),
    ("class", re.compile(r"class\s+([A-Za-z_$][\w$]*)")),
    ("arrow_function", re.compile(r"export\s+const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>")),
    ("arrow_function", re.compile(r"const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>")),
]


def analyze_javascript(repo: Path, files: list[Path], custom_terms: list[str] | None = None) -> list[AnalysisTarget]:
    targets: list[AnalysisTarget] = []
    for path in files:
        if path.suffix not in JS_EXT:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        imports = _imports(text)
        found: set[tuple[str, int]] = set()
        for kind, pattern in PATTERNS:
            for match in pattern.finditer(text):
                name = match.group(1)
                start = text.count("\n", 0, match.start()) + 1
                end = _find_block_end(text, match.end(), start)
                if (name, start) in found:
                    continue
                found.add((name, start))
                segment = "\n".join(text.splitlines()[start - 1 : end])
                public = _is_public(name, text, match.start(), path)
                reasons = []
                if public:
                    reasons.append("exported symbol, route handler, component, hook, or public module function")
                if _looks_route(path, name, segment):
                    reasons.append("route/controller/handler pattern detected")
                    public = True
                target = Target(relpath(path, repo), name, _language_for(path), kind, start, end)
                targets.append(AnalysisTarget(target, imports, risk_tags_for(path, name, segment, custom_terms), token_complexity(segment), public, reasons, "javascript-token"))
        if not targets or not any(t.target.path == relpath(path, repo) for t in targets):
            lines = max(1, len(text.splitlines()))
            public = _looks_route(path, path.stem, text)
            reasons = ["file-level JS/TS fallback"]
            if public:
                reasons.append("route-like file path")
            target = Target(relpath(path, repo), None, _language_for(path), "module", 1, lines)
            targets.append(AnalysisTarget(target, imports, risk_tags_for(path, None, text, custom_terms), token_complexity(text), public, reasons, "javascript-token"))
    return targets


def _language_for(path: Path) -> str:
    return "typescript" if path.suffix in {".ts", ".tsx"} else "javascript"


def _imports(text: str) -> list[str]:
    values: list[str] = []
    for match in re.finditer(r"import\s+.*?\s+from\s+['\"]([^'\"]+)['\"]|require\(['\"]([^'\"]+)['\"]\)", text):
        values.append(match.group(1) or match.group(2))
    return sorted(set(values))[:50]


def _find_block_end(text: str, start_idx: int, start_line: int) -> int:
    brace = text.find("{", start_idx)
    if brace == -1:
        return min(start_line + 20, len(text.splitlines()))
    depth = 0
    for idx in range(brace, len(text)):
        char = text[idx]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text.count("\n", 0, idx) + 1
    return len(text.splitlines())


def _is_public(name: str, text: str, start: int, path: Path) -> bool:
    prefix = text[max(0, start - 80) : start]
    if "export" in prefix or re.search(rf"export\s+\{{[^}}]*\b{name}\b", text):
        return True
    return name[0].isupper() or name.startswith("use") or _looks_route(path, name, text)


def _looks_route(path: Path, name: str, text: str) -> bool:
    lower = path.as_posix().lower()
    if "/api/" in lower or "route." in lower or name in {"GET", "POST", "PUT", "DELETE", "PATCH"}:
        return True
    return any(term in text for term in [".get(", ".post(", "router.", "fastify.", "procedure.", "serverAction"])

