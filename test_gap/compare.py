from __future__ import annotations

from pathlib import Path
from typing import Any

from .utils import read_json, write_json


def compare_reports(before_path: Path, after_path: Path, top: int = 10) -> dict[str, Any]:
    before = read_json(before_path)
    after = read_json(after_path)
    b = {item["id"]: item for item in before.get("findings", [])}
    a = {item["id"]: item for item in after.get("findings", [])}
    reduced = []
    unchanged = []
    new = []
    resolved = []
    for fid, item in b.items():
        if fid not in a:
            resolved.append(_brief(item, after_score=None))
        else:
            delta = item["risk"]["score"] - a[fid]["risk"]["score"]
            entry = _brief(item, a[fid]["risk"]["score"])
            entry["delta"] = delta
            if delta > 0:
                reduced.append(entry)
            else:
                unchanged.append(entry)
    for fid, item in a.items():
        if fid not in b:
            new.append(_brief(item, item["risk"]["score"]))
    return {
        "before_high_risk_gaps": before.get("summary", {}).get("high_risk_gaps", 0),
        "after_high_risk_gaps": after.get("summary", {}).get("high_risk_gaps", 0),
        "before_mean_top_10_risk": _mean_top(before),
        "after_mean_top_10_risk": _mean_top(after),
        "reduced": sorted(reduced, key=lambda x: -x.get("delta", 0))[:top],
        "resolved": resolved[:top],
        "new": sorted(new, key=lambda x: -x["after_score"])[:top],
        "unchanged": unchanged[:top],
    }


def format_compare(data: dict[str, Any], fmt: str = "text", show_resolved: bool = False, show_new: bool = False, show_unchanged: bool = False) -> str:
    if fmt == "json":
        import json

        return json.dumps(data, indent=2) + "\n"
    lines = [
        f"High-risk gaps: {data['before_high_risk_gaps']} -> {data['after_high_risk_gaps']}",
        f"Mean top-10 risk: {data['before_mean_top_10_risk']} -> {data['after_mean_top_10_risk']}",
        "",
        "Largest reductions:",
    ]
    if data["reduced"]:
        for item in data["reduced"]:
            lines.append(f"- {item['target']} {item['before_score']} -> {item['after_score']}")
    else:
        lines.append("- none")
    if show_resolved:
        lines.append("\nResolved findings:")
        lines.extend(f"- {item['target']} {item['before_score']} -> resolved" for item in data["resolved"] or [])
    if show_new:
        lines.append("\nNew findings:")
        lines.extend(f"- {item['target']} risk {item['after_score']}" for item in data["new"] or [])
    if show_unchanged:
        lines.append("\nUnchanged or increased:")
        lines.extend(f"- {item['target']} {item['before_score']} -> {item['after_score']}" for item in data["unchanged"] or [])
    if fmt == "markdown":
        return "\n".join(["# test-gap Comparison", "", *lines]) + "\n"
    return "\n".join(lines) + "\n"


def write_compare(path: Path, data: dict[str, Any], fmt: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        write_json(path, data)
    else:
        path.write_text(format_compare(data, fmt), encoding="utf-8")


def _brief(item: dict[str, Any], after_score: int | None) -> dict[str, Any]:
    return {
        "id": item["id"],
        "target": item["target"]["path"] + (f"::{item['target']['symbol']}" if item["target"].get("symbol") else ""),
        "before_score": item["risk"]["score"],
        "after_score": after_score,
    }


def _mean_top(report: dict[str, Any]) -> float:
    scores = [item["risk"]["score"] for item in report.get("findings", [])[:10]]
    return round(sum(scores) / len(scores), 2) if scores else 0.0

