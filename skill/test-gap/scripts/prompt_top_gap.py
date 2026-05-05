#!/usr/bin/env python3
import json
from pathlib import Path

data = json.loads(Path("reports/test-gap-before/test-gap.json").read_text(encoding="utf-8"))
for finding in data.get("findings", [])[:1]:
    print(f"{finding['target']['path']} risk {finding['risk']['score']}")

