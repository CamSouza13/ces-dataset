import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate import validate  # noqa: E402


@pytest.fixture
def data(tmp_path):
    dst = tmp_path / "data"
    shutil.copytree(ROOT / "data", dst)
    return dst


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_shipped_data_is_valid():
    errors, _ = validate(ROOT / "data")
    assert errors == []


def test_unknown_source_is_caught(data):
    edit(data / "measurements.csv", "M0001,facility,F001,total_area,160,m2,,S001", "M0001,facility,F001,total_area,160,m2,,S999")
    errors, _ = validate(data)
    assert any("unknown source_id 'S999'" in e for e in errors)


def test_bad_unit_is_caught(data):
    edit(data / "measurements.csv", "total_volume,500,m3", "total_volume,500,liters")
    errors, _ = validate(data)
    assert any("unit 'liters' not allowed" in e for e in errors)


def test_non_numeric_value_is_caught(data):
    edit(data / "measurements.csv", "material_closure,98.2", "material_closure,high")
    errors, _ = validate(data)
    assert any("not a finite number" in e for e in errors)


def test_missing_locator_is_caught(data):
    edit(data / "measurements.csv", "S001,Section 3.6,machine_verified,2026-11-29,\nM0006", "S001,,machine_verified,2026-11-29,\nM0006")
    errors, _ = validate(data)
    assert any("locator is required" in e for e in errors)


def test_duplicate_id_is_caught(data):
    edit(data / "measurements.csv", "M0002,", "M0001,")
    errors, _ = validate(data)
    assert any("duplicate measurement_id" in e for e in errors)


def test_unknown_entity_is_caught(data):
    edit(data / "measurements.csv", "M0003,experiment,E001", "M0003,experiment,E777")
    errors, _ = validate(data)
    assert any("unknown experiment id 'E777'" in e for e in errors)


def test_machine_extracted_records_raise_a_warning():
    _, warnings = validate(ROOT / "data")
    assert any("await a human check" in w for w in warnings)
