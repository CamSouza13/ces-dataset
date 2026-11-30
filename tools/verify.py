#!/usr/bin/env python3
"""Record a human check of measurements against their sources.

Usage: python tools/verify.py [--source S001] [--data data_dir]

For every measurement that no person has checked, the script prints the
value, the source citation, and the locator. Open the source, compare, and
answer:

    y  the value, unit, and basis match the source: mark human_checked
    n  the value is wrong: leave it unchanged and add a note
    s  skip
    q  save and quit

Only a person who has read the source should answer y. The file is saved
after every answer.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
HUMAN_LEVELS = ("human_checked", "author_confirmed")


def _read(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return list(reader.fieldnames or []), list(reader)


def _write(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def pending(rows: list[dict[str, str]], source: str | None = None) -> list[dict[str, str]]:
    return [r for r in rows if r["verification"] not in HUMAN_LEVELS and (source is None or r["source_id"] == source)]


def run(data_dir: Path, source: str | None = None, ask: Callable[[str], str] = input,
        say: Callable[[str], None] = print) -> dict[str, int]:
    fields, rows = _read(data_dir / "measurements.csv")
    sources = {s["source_id"]: s for s in _read(data_dir / "sources.csv")[1]}
    counts = {"checked": 0, "flagged": 0, "skipped": 0}
    todo = pending(rows, source)
    say(f"{len(todo)} measurements await a human check.")
    for n, row in enumerate(todo, 1):
        src = sources.get(row["source_id"], {})
        say("")
        say(f"[{n}/{len(todo)}] {row['measurement_id']}  {row['entity_type']} {row['entity_id']}  {row['quantity']}")
        say(f"  value:   {row['value']} {row['unit']}" + (f"  ({row['basis']})" if row["basis"] else ""))
        say(f"  source:  {src.get('citation', row['source_id'])}")
        link = f"https://doi.org/{src['doi']}" if src.get("doi") else src.get("url", "")
        if link:
            say(f"  link:    {link}")
        say(f"  locator: {row['locator']}")
        answer = ask("  matches the source? [y/n/s/q] ").strip().lower()
        if answer == "q":
            break
        if answer == "y":
            row["verification"] = "human_checked"
            counts["checked"] += 1
        elif answer == "n":
            note = ask("  what does the source say? ").strip()
            row["notes"] = "; ".join(x for x in (row["notes"], f"human check disagrees: {note}" if note else "human check disagrees") if x)
            counts["flagged"] += 1
        else:
            counts["skipped"] += 1
            continue
        _write(data_dir / "measurements.csv", fields, rows)
    say("")
    say(f"{counts['checked']} marked human_checked, {counts['flagged']} flagged, {counts['skipped']} skipped.")
    return counts


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Record a human check of measurements against their sources.")
    p.add_argument("--source", help="only measurements from this source_id")
    p.add_argument("--data", default=str(ROOT / "data"))
    a = p.parse_args(argv)
    run(Path(a.data), a.source)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
