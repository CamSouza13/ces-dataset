#!/usr/bin/env python3
"""Validate the closed ecological system dataset.

Usage: python tools/validate.py [data_dir]

Exit status is 0 when no errors are found. Warnings do not change the status.
Only the Python standard library is required.
"""
from __future__ import annotations

import csv
import math
import re
import sys
from datetime import date
from pathlib import Path

SCHEMA: dict[str, dict[str, bool]] = {
    # table: {column: required}
    "sources": {"source_id": True, "citation": True, "year": True, "doi": False, "url": False,
                "source_type": True, "bibliographic_status": True, "retrieved_on": True},
    "facilities": {"facility_id": True, "name": True, "country": True, "institution": False,
                   "source_id": True, "locator": True},
    "experiments": {"experiment_id": True, "facility_id": True, "name": True, "duration_days": False,
                    "crew_size": False, "source_id": True, "locator": True, "notes": False},
    "crops": {"crop_id": True, "common_name": True, "scientific_name": True},
    "processes": {"process_id": True, "name": True, "category": True},
    "quantities": {"quantity": True, "definition": True, "allowed_units": True},
    "measurements": {"measurement_id": True, "entity_type": True, "entity_id": True, "quantity": True,
                     "value": True, "unit": True, "basis": False, "source_id": True, "locator": True,
                     "verification": True, "extracted_on": True, "notes": False},
}
ID_PATTERN = {"sources": ("source_id", r"S\d{3,}"), "facilities": ("facility_id", r"F\d{3,}"),
              "experiments": ("experiment_id", r"E\d{3,}"), "crops": ("crop_id", r"C\d{3,}"), "processes": ("process_id", r"P\d{3,}"), "measurements": ("measurement_id", r"M\d{4,}"),
              "quantities": ("quantity", r"[a-z][a-z0-9_]*")}
SOURCE_TYPES = {"primary", "review", "perspective", "encyclopedia", "report", "thesis", "dataset", "presentation"}
# complete: full citation confirmed. doi_only: identifier only.
# incomplete: title and identifier confirmed, author list not confirmed.
BIB_STATUS = {"complete", "doi_only", "incomplete"}
# machine_extracted: one automated read. machine_verified: two independent
# automated reads agree. human_checked: a person compared the row with the source.
VERIFICATION = {"machine_extracted", "machine_verified", "human_checked", "author_confirmed"}
HUMAN_LEVELS = {"human_checked", "author_confirmed"}
ENTITY_TYPES = {"facility": "facilities", "experiment": "experiments", "crop": "crops", "process": "processes"}


def read_table(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return list(reader.fieldnames or []), [dict(r) for r in reader]


def _is_date(text: str) -> bool:
    try:
        date.fromisoformat(text)
        return True
    except ValueError:
        return False


def _is_number(text: str) -> bool:
    try:
        return math.isfinite(float(text))
    except ValueError:
        return False


def validate(data_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    tables: dict[str, list[dict[str, str]]] = {}

    for name, columns in SCHEMA.items():
        path = data_dir / f"{name}.csv"
        if not path.is_file():
            errors.append(f"{name}.csv: file is missing")
            tables[name] = []
            continue
        header, rows = read_table(path)
        if header != list(columns):
            errors.append(f"{name}.csv: header must be {list(columns)}, found {header}")
            tables[name] = []
            continue
        tables[name] = rows
        key, pattern = ID_PATTERN[name]
        seen: set[str] = set()
        for i, row in enumerate(rows, start=2):
            where = f"{name}.csv line {i}"
            for col, required in columns.items():
                value = (row.get(col) or "").strip()
                if required and not value:
                    errors.append(f"{where}: {col} is required")
                if value != (row.get(col) or ""):
                    errors.append(f"{where}: {col} has leading or trailing whitespace")
            ident = row[key]
            if ident and not re.fullmatch(pattern, ident):
                errors.append(f"{where}: {key} {ident!r} does not match {pattern}")
            if ident in seen:
                errors.append(f"{where}: duplicate {key} {ident!r}")
            seen.add(ident)

    ids = {name: {r[ID_PATTERN[name][0]] for r in rows} for name, rows in tables.items()}
    units = {r["quantity"]: set(r["allowed_units"].split("|")) for r in tables["quantities"]}

    for i, r in enumerate(tables["sources"], start=2):
        where = f"sources.csv line {i}"
        if r["source_type"] not in SOURCE_TYPES:
            errors.append(f"{where}: source_type must be one of {sorted(SOURCE_TYPES)}")
        if r["bibliographic_status"] not in BIB_STATUS:
            errors.append(f"{where}: bibliographic_status must be one of {sorted(BIB_STATUS)}")
        elif r["bibliographic_status"] != "complete":
            warnings.append(f"{where}: {r['source_id']} has an incomplete citation ({r['bibliographic_status']})")
        if not re.fullmatch(r"\d{4}", r["year"]):
            errors.append(f"{where}: year must be four digits")
        if not r["doi"] and not r["url"]:
            errors.append(f"{where}: a doi or url is required")
        if r["doi"] and not re.fullmatch(r"10\.\d{4,9}/\S+", r["doi"]):
            errors.append(f"{where}: doi {r['doi']!r} is malformed")
        if not _is_date(r["retrieved_on"]):
            errors.append(f"{where}: retrieved_on must be an ISO date")

    for name in ("facilities", "experiments", "measurements"):
        for i, r in enumerate(tables[name], start=2):
            if r["source_id"] not in ids["sources"]:
                errors.append(f"{name}.csv line {i}: unknown source_id {r['source_id']!r}")

    for i, r in enumerate(tables["experiments"], start=2):
        where = f"experiments.csv line {i}"
        if r["facility_id"] not in ids["facilities"]:
            errors.append(f"{where}: unknown facility_id {r['facility_id']!r}")
        for col in ("duration_days", "crew_size"):
            if r[col] and not (_is_number(r[col]) and float(r[col]) > 0):
                errors.append(f"{where}: {col} must be a positive number")

    for i, r in enumerate(tables["measurements"], start=2):
        where = f"measurements.csv line {i}"
        table = ENTITY_TYPES.get(r["entity_type"])
        if table is None:
            errors.append(f"{where}: entity_type must be one of {sorted(ENTITY_TYPES)}")
        elif r["entity_id"] not in ids[table]:
            errors.append(f"{where}: unknown {r['entity_type']} id {r['entity_id']!r}")
        if r["quantity"] not in units:
            errors.append(f"{where}: unknown quantity {r['quantity']!r}")
        elif r["unit"] not in units[r["quantity"]]:
            errors.append(f"{where}: unit {r['unit']!r} not allowed for {r['quantity']} "
                          f"(allowed: {sorted(units[r['quantity']])})")
        if not _is_number(r["value"]):
            errors.append(f"{where}: value {r['value']!r} is not a finite number")
        elif r["unit"] == "percent" and not 0 <= float(r["value"]) <= 100:
            warnings.append(f"{where}: percent value {r['value']} lies outside 0 to 100")
        if r["verification"] not in VERIFICATION:
            errors.append(f"{where}: verification must be one of {sorted(VERIFICATION)}")
        if not _is_date(r["extracted_on"]):
            errors.append(f"{where}: extracted_on must be an ISO date")

    unchecked = sum(r["verification"] not in HUMAN_LEVELS for r in tables["measurements"])
    if unchecked:
        warnings.append(f"measurements.csv: {unchecked} of {len(tables['measurements'])} "
                        "records await a human check")
    return errors, warnings


def main(argv: list[str]) -> int:
    data_dir = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent / "data"
    errors, warnings = validate(data_dir)
    for w in warnings:
        print(f"WARNING {w}")
    for e in errors:
        print(f"ERROR   {e}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
