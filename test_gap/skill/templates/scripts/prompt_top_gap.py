#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("report", nargs="?", default="reports/test-gap-before/test-gap.json")
    parser.add_argument("--top", type=int, default=1)
    args = parser.parse_args()
    data = json.loads(Path(args.report).read_text(encoding="utf-8"))
    for finding in data.get("findings", [])[: args.top]:
        print(f"{finding['target']['path']}::{finding['target'].get('symbol') or ''} risk {finding['risk']['score']}")
        print("Suggested tests:")
        for item in finding.get("suggested_tests", []):
            print(f"- {item['name']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

