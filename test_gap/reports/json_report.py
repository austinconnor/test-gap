from __future__ import annotations

from pathlib import Path

from test_gap.models import ScanResult
from test_gap.utils import write_json


def write_json_report(path: Path, result: ScanResult) -> None:
    write_json(path, result.to_dict())

