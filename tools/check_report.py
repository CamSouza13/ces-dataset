#!/usr/bin/env python3
"""Check a MI-CES report against the schema and score its completeness.

Usage: python tools/check_report.py report.json [--strict]

Exit status is 0 when the report is valid. With --strict, any item marked
not_extracted is an error.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "standard" / "report.schema.json"


def _items(node, path=""):
    """Yield (path, item) for every checklist item (objects that carry a status)."""
    if isinstance(node, dict):
        if "status" in node:
            yield path, node
            return
        for key, value in node.items():
            yield from _items(value, f"{path}.{key}" if path else key)


def check(report: dict, strict: bool = False) -> tuple[list[str], dict]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = [f"{'/'.join(str(p) for p in e.absolute_path) or '(root)'}: {e.message}"
              for e in sorted(validator.iter_errors(report), key=lambda e: list(e.absolute_path))]
    items = list(_items({k: v for k, v in report.items() if k not in ("standard_version", "sources")}))
    counts = {"reported": 0, "not_reported": 0, "not_extracted": 0}
    missing = []
    for path, item in items:
        status = item.get("status")
        if status in counts:
            counts[status] += 1
        if status != "reported":
            missing.append((path, status))
        if strict and status == "not_extracted":
            errors.append(f"{path}: not_extracted is not allowed with --strict")
    total = len(items)
    summary = {"total": total, **counts, "completeness": counts["reported"] / total if total else 0.0,
               "missing": missing}
    return errors, summary


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    strict = "--strict" in argv
    if len(args) != 1:
        print(__doc__)
        return 2
    report = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    errors, summary = check(report, strict)
    for e in errors:
        print(f"ERROR   {e}")
    print(f"{summary['reported']} of {summary['total']} items reported "
          f"({100 * summary['completeness']:.0f}%); {summary['not_reported']} not reported, "
          f"{summary['not_extracted']} not extracted")
    for path, status in summary["missing"]:
        print(f"  {status:14s} {path}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
