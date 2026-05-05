from __future__ import annotations

import json
from pathlib import Path

from .config import DEFAULT_IGNORES, SECRET_FILE_NAMES, Config
from .models import DiscoveredProject
from .utils import matches_any, relpath


PY_EXT = {".py"}
JS_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
GENERIC_EXT = {".go", ".rs", ".java", ".cs", ".rb", ".php", ".swift", ".kt", ".scala", ".cpp", ".c", ".h"}
SOURCE_EXT = PY_EXT | JS_EXT | GENERIC_EXT
CONFIG_NAMES = {
    "pyproject.toml",
    "setup.py",
    "requirements.txt",
    "pytest.ini",
    "tox.ini",
    "noxfile.py",
    "package.json",
    "tsconfig.json",
    "vite.config.js",
    "vite.config.ts",
    "jest.config.js",
    "vitest.config.ts",
    "playwright.config.ts",
}
COVERAGE_NAMES = {"coverage.xml", "cobertura.xml", "lcov.info"}


def discover_project(repo: Path, cfg: Config, include: list[str] | None = None, exclude: list[str] | None = None) -> DiscoveredProject:
    repo = repo.resolve()
    if not repo.exists():
        raise FileNotFoundError(f"Repo path does not exist: {repo}")
    include = include or []
    exclude = [*(cfg.exclude or []), *(exclude or [])]
    source_files: list[Path] = []
    test_files: list[Path] = []
    config_files: list[Path] = []
    coverage_files: list[Path] = []
    warnings: list[str] = []
    for path in repo.rglob("*"):
        if _is_ignored(path, repo, exclude):
            continue
        if path.is_dir():
            continue
        rel = relpath(path, repo)
        if include and not matches_any(rel, include):
            continue
        name = path.name
        if name in SECRET_FILE_NAMES or name.startswith(".env"):
            continue
        if name in CONFIG_NAMES or name.endswith((".config.js", ".config.ts")):
            config_files.append(path)
        if name in COVERAGE_NAMES or rel.endswith(("coverage.xml", "lcov.info")):
            coverage_files.append(path)
        if path.suffix.lower() in SOURCE_EXT:
            if is_test_file(path, repo):
                test_files.append(path)
            else:
                source_files.append(path)
    languages = detect_languages(repo, source_files, config_files)
    package_managers = detect_package_managers(repo, config_files)
    test_frameworks = detect_test_frameworks(repo, config_files, test_files)
    if not source_files:
        warnings.append("No source files found after ignores and excludes.")
    return DiscoveredProject(repo, sorted(source_files), sorted(test_files), sorted(config_files), sorted(coverage_files), languages, package_managers, test_frameworks, warnings)


def _is_ignored(path: Path, repo: Path, exclude: list[str]) -> bool:
    if path.is_file() and path.name in COVERAGE_NAMES:
        return False
    try:
        parts = path.relative_to(repo).parts
    except ValueError:
        parts = path.parts
    if any(part in DEFAULT_IGNORES for part in parts):
        return True
    rel = "/".join(parts)
    return matches_any(rel, exclude)


def is_test_file(path: Path, repo: Path | None = None) -> bool:
    lower = path.as_posix().lower()
    name = path.name.lower()
    parts = {p.lower() for p in path.parts}
    return (
        "tests" in parts
        or "__tests__" in parts
        or name.startswith("test_")
        or name.endswith("_test.py")
        or name.endswith(".test.ts")
        or name.endswith(".test.tsx")
        or name.endswith(".spec.ts")
        or name.endswith(".spec.tsx")
        or ".test." in name
        or ".spec." in name
        or "/test/" in lower
    )


def detect_languages(repo: Path, source_files: list[Path], config_files: list[Path]) -> list[str]:
    languages: set[str] = set()
    names = {p.name for p in config_files}
    if names & {"pyproject.toml", "setup.py", "requirements.txt", "pytest.ini"} or any(p.suffix == ".py" for p in source_files):
        languages.add("python")
    if names & {"package.json", "tsconfig.json"} or any(p.suffix in {".ts", ".tsx"} for p in source_files):
        languages.add("typescript")
    elif any(p.suffix in {".js", ".jsx", ".mjs", ".cjs"} for p in source_files):
        languages.add("javascript")
    if any(p.suffix.lower() in GENERIC_EXT for p in source_files):
        languages.add("generic")
    return sorted(languages) or ["generic"]


def detect_package_managers(repo: Path, config_files: list[Path]) -> list[str]:
    found: set[str] = set()
    names = {p.name for p in config_files}
    if (repo / "uv.lock").exists() or (repo / "pyproject.toml").exists():
        found.add("uv" if (repo / "uv.lock").exists() else "pip")
    if "requirements.txt" in names:
        found.add("pip")
    if (repo / "poetry.lock").exists():
        found.add("poetry")
    if (repo / "Pipfile").exists():
        found.add("pipenv")
    if (repo / "package.json").exists():
        found.add("npm")
        try:
            data = json.loads((repo / "package.json").read_text(encoding="utf-8"))
            pm = str(data.get("packageManager", ""))
            if pm.startswith("pnpm"):
                found.add("pnpm")
            elif pm.startswith("yarn"):
                found.add("yarn")
            elif pm.startswith("bun"):
                found.add("bun")
        except Exception:
            pass
    for lock, pm in [("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("bun.lockb", "bun"), ("package-lock.json", "npm")]:
        if (repo / lock).exists():
            found.add(pm)
    return sorted(found)


def detect_test_frameworks(repo: Path, config_files: list[Path], test_files: list[Path]) -> list[str]:
    found: set[str] = set()
    if (repo / "pytest.ini").exists() or any(p.name == "pyproject.toml" for p in config_files):
        found.add("pytest")
    for test in test_files[:50]:
        try:
            text = test.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if "pytest" in text or "def test_" in text:
            found.add("pytest")
        if "unittest" in text:
            found.add("unittest")
        if "vitest" in text or "vi." in text:
            found.add("vitest")
        if "jest" in text:
            found.add("jest")
        if "describe(" in text or "it(" in text or "test(" in text:
            found.add("vitest" if "vitest" in text else "jest")
        if "playwright" in text:
            found.add("playwright")
        if "cypress" in text:
            found.add("cypress")
    if (repo / "package.json").exists():
        try:
            data = json.loads((repo / "package.json").read_text(encoding="utf-8"))
            deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
            for fw in ["jest", "vitest", "mocha", "playwright", "cypress"]:
                if fw in deps:
                    found.add(fw)
        except Exception:
            pass
    return sorted(found)
