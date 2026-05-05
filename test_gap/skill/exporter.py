from __future__ import annotations

import shutil
from pathlib import Path


def export_skill(out_dir: Path, agent: str = "generic", overwrite: bool = False) -> None:
    if out_dir.exists() and any(out_dir.iterdir()) and not overwrite:
        raise FileExistsError(f"{out_dir} exists and is not empty; pass --overwrite")
    if out_dir.exists() and overwrite:
        shutil.rmtree(out_dir)
    template = Path(__file__).parent / "templates"
    shutil.copytree(template, out_dir)
    skill = out_dir / "SKILL.md"
    text = skill.read_text(encoding="utf-8").replace("{{agent}}", agent)
    skill.write_text(text, encoding="utf-8")

