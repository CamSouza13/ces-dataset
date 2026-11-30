import copy
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_site import build  # noqa: E402
from check_report import check  # noqa: E402

EXAMPLE = json.loads((ROOT / "standard" / "examples" / "lunar-palace-365.json").read_text())


def test_example_report_is_valid():
    errors, summary = check(EXAMPLE)
    assert errors == []
    assert summary["total"] == 21
    assert summary["reported"] == 16
    assert summary["not_reported"] == 5
    assert summary["not_extracted"] == 0


def test_strict_mode_rejects_not_extracted():
    assert check(EXAMPLE, strict=True)[0] == []
    bad = copy.deepcopy(EXAMPLE)
    bad["facility"]["leak_rate"] = {"status": "not_extracted"}
    errors, _ = check(bad, strict=True)
    assert len(errors) == 1


def test_missing_section_is_an_error():
    bad = copy.deepcopy(EXAMPLE)
    del bad["closure"]
    errors, _ = check(bad)
    assert any("closure" in e for e in errors)


def test_reported_item_needs_value_and_unit():
    bad = copy.deepcopy(EXAMPLE)
    bad["facility"]["enclosed_volume"] = {"status": "reported", "value": 500}
    errors, _ = check(bad)
    assert errors


def test_fully_reported_document_scores_one():
    full = copy.deepcopy(EXAMPLE)

    def fill(node):
        for key, value in node.items():
            if isinstance(value, dict) and value.get("status") == "not_reported":
                node[key] = {"status": "reported", "text": "stated"}
            elif isinstance(value, dict):
                fill(value)
    fill(full)
    errors, summary = check(full, strict=True)
    assert errors == []
    assert summary["completeness"] == 1.0


def test_example_values_agree_with_dataset():
    import csv
    with open(ROOT / "data" / "measurements.csv", newline="") as fh:
        rows = {(r["entity_id"], r["quantity"]): float(r["value"]) for r in csv.DictReader(fh)}
    assert EXAMPLE["facility"]["enclosed_volume"]["value"] == rows[("F001", "total_volume")]
    assert EXAMPLE["facility"]["floor_area"]["value"] == rows[("F001", "total_area")]
    assert EXAMPLE["closure"]["value"]["value"] == rows[("E001", "material_closure")]
    assert EXAMPLE["regeneration"]["food"]["value"] == rows[("E001", "food_regeneration_dry")]
    assert EXAMPLE["biological_components"]["planting_area"]["value"] == rows[("E001", "planting_area")]
    assert EXAMPLE["facility"]["leak_rate"]["value"] == rows[("F001", "leak_rate")]


def test_site_contains_every_measurement(tmp_path):
    out = tmp_path / "index.html"
    data = build(ROOT / "data", out, "2026-11-29")
    page = out.read_text(encoding="utf-8")
    payload = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1)
    embedded = json.loads(payload.replace("<\\/", "</"))
    assert [m["measurement_id"] for m in embedded["measurements"]] == [m["measurement_id"] for m in data["measurements"]]
    assert "0 of %d measurements have been checked by a person" % len(data["measurements"]) in page


def test_committed_site_is_current():
    committed = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    import csv
    with open(ROOT / "data" / "measurements.csv", newline="") as fh:
        ids = [r["measurement_id"] for r in csv.DictReader(fh)]
    for mid in ids:
        assert mid in committed


@pytest.mark.parametrize("name, items", [("hydroponic", 27), ("ras", 33), ("aquaponic", 27)])
def test_variant_templates_are_valid_and_empty(name, items):
    template = json.loads((ROOT / "standard" / "templates" / f"{name}.template.json").read_text())
    errors, summary = check(template)
    assert errors == []
    assert summary["total"] == items
    assert summary["reported"] == 0


def test_variant_report_with_values_scores_and_validates():
    report = json.loads((ROOT / "standard" / "templates" / "ras.template.json").read_text())
    report["feed"]["feed_rate"] = {"status": "reported", "value": 60, "unit": "kg/day"}
    report["treatment"]["biofilter_type"] = {"status": "reported", "text": "moving bed"}
    errors, summary = check(report, strict=True)
    assert errors == [] and summary["reported"] == 2
    report["feed"]["feed_rate"] = {"status": "reported", "value": "sixty", "unit": "kg/day"}
    assert check(report)[0]


def test_unknown_standard_is_rejected():
    errors, _ = check({"standard": "mushroom"})
    assert errors and "unknown standard" in errors[0]


def test_process_measurements_are_in_the_portal(tmp_path):
    out = tmp_path / "index.html"
    data = build(ROOT / "data", out, "2026-11-29")
    assert len(data["processes"]) == 6
    assert any(m["entity_type"] == "process" for m in data["measurements"])
