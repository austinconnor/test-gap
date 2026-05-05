from __future__ import annotations

import ast
from pathlib import Path

from test_gap.analysis.base import risk_tags_for
from test_gap.models import AnalysisTarget, Target
from test_gap.utils import relpath


def analyze_python(repo: Path, files: list[Path], custom_terms: list[str] | None = None) -> list[AnalysisTarget]:
    targets: list[AnalysisTarget] = []
    for path in files:
        if path.suffix != ".py":
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError:
            targets.append(_module_target(repo, path, text, ["syntax error; using module fallback"], custom_terms))
            continue
        imports = _imports(tree)
        module_added = False
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                symbol = node.name
                if symbol.startswith("_") and not _is_public_decorated(node):
                    continue
                line_start = getattr(node, "lineno", 1)
                line_end = getattr(node, "end_lineno", line_start)
                segment = "\n".join(text.splitlines()[line_start - 1 : line_end])
                complexity = _complexity(node)
                public = not symbol.startswith("_") or _is_public_decorated(node) or _looks_cli_handler(symbol, segment)
                reasons = []
                if public:
                    reasons.append("module-level public function/class or decorated entrypoint")
                if _is_public_decorated(node):
                    reasons.append("route/command-style decorator detected")
                kind = "class" if isinstance(node, ast.ClassDef) else ("async_function" if isinstance(node, ast.AsyncFunctionDef) else "function")
                target = Target(relpath(path, repo), symbol, "python", kind, line_start, line_end)
                targets.append(AnalysisTarget(target, imports, risk_tags_for(path, symbol, segment, custom_terms), complexity, public, reasons, "python-ast"))
                module_added = True
        if not module_added:
            targets.append(_module_target(repo, path, text, ["no public functions/classes; using module target"], custom_terms))
    return targets


def _module_target(repo: Path, path: Path, text: str, reasons: list[str], custom_terms: list[str] | None) -> AnalysisTarget:
    lines = max(1, len(text.splitlines()))
    target = Target(relpath(path, repo), None, "python", "module", 1, lines)
    try:
        tree = ast.parse(text)
        imports = _imports(tree)
        complexity = _complexity(tree)
    except SyntaxError:
        imports = []
        complexity = {"branches": text.count("if "), "loops": text.count("for "), "try_except": text.count("try:"), "boolean_ops": text.count(" and ") + text.count(" or "), "returns": text.count("return "), "raises": text.count("raise "), "nested_depth": 0, "input_paths": text.count("input")}
    return AnalysisTarget(target, imports, risk_tags_for(path, None, text, custom_terms), complexity, False, reasons, "python-ast")


def _imports(tree: ast.AST) -> list[str]:
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append(node.module or "")
    return sorted({item for item in imports if item})[:50]


def _complexity(node: ast.AST) -> dict[str, int]:
    branches = loops = tries = bools = returns = raises = input_paths = 0
    max_depth = 0

    def visit(current: ast.AST, depth: int) -> None:
        nonlocal branches, loops, tries, bools, returns, raises, input_paths, max_depth
        max_depth = max(max_depth, depth)
        if isinstance(current, (ast.If, ast.IfExp, ast.Match)):
            branches += 1
            depth += 1
        elif isinstance(current, (ast.For, ast.AsyncFor, ast.While)):
            loops += 1
            depth += 1
        elif isinstance(current, ast.Try):
            tries += 1 + len(current.handlers)
            depth += 1
        elif isinstance(current, ast.BoolOp):
            bools += max(1, len(current.values) - 1)
        elif isinstance(current, ast.Return):
            returns += 1
        elif isinstance(current, ast.Raise):
            raises += 1
        elif isinstance(current, ast.Name) and current.id.lower() in {"request", "payload", "data", "input", "args", "argv"}:
            input_paths += 1
        for child in ast.iter_child_nodes(current):
            visit(child, depth)

    visit(node, 0)
    return {
        "branches": branches,
        "loops": loops,
        "try_except": tries,
        "boolean_ops": bools,
        "returns": returns,
        "raises": raises,
        "nested_depth": max_depth,
        "input_paths": input_paths,
    }


def _is_public_decorated(node: ast.AST) -> bool:
    decorators = getattr(node, "decorator_list", [])
    for dec in decorators:
        text = ast.unparse(dec) if hasattr(ast, "unparse") else ""
        if any(term in text.lower() for term in ["route", "command", "handler", "api", "click", "typer"]):
            return True
    return False


def _looks_cli_handler(symbol: str, text: str) -> bool:
    return symbol in {"main", "cli"} or "argparse" in text or "click." in text or "typer." in text

