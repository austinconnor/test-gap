from __future__ import annotations

import subprocess
from pathlib import Path

from .models import GitInfo


def inspect_git(repo: Path, base_ref: str | None = None) -> GitInfo:
    try:
        head = _git(repo, ["rev-parse", "HEAD"])
    except Exception as exc:
        return GitInfo(available=False, base_ref=base_ref, warning=str(exc))
    changed: list[str] = []
    if base_ref:
        try:
            changed = [line.strip() for line in _git(repo, ["diff", "--name-only", base_ref]).splitlines() if line.strip()]
        except Exception as exc:
            return GitInfo(available=True, head=head, base_ref=base_ref, warning=f"Could not diff {base_ref}: {exc}")
    else:
        try:
            changed = [line.strip() for line in _git(repo, ["diff", "--name-only", "HEAD"]).splitlines() if line.strip()]
        except Exception:
            changed = []
    return GitInfo(available=True, head=head, base_ref=base_ref, changed_files=changed)


def _git(repo: Path, args: list[str]) -> str:
    result = subprocess.run(["git", *args], cwd=repo, text=True, capture_output=True, timeout=10, check=True)
    return result.stdout.strip()

