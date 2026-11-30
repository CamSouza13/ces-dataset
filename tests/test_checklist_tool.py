"""The browser checklist tool must agree with tools/check_report.py."""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_checklist import SCHEMAS, build  # noqa: E402
from build_site import citation  # noqa: E402
from check_report import check  # noqa: E402
import verify  # noqa: E402

JS = ROOT / "docs" / "checklist.js"
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
COUNTS = {"report.schema.json": 21, "hydroponic.schema.json": 27, "ras.schema.json": 33, "aquaponic.schema.json": 27}


def js(expr, *args):
    script = "const C=require(process.argv[1]);const a=JSON.parse(process.argv[2]);console.log(JSON.stringify(" + expr + "))"
    out = subprocess.run(["node", "-e", script, str(JS), json.dumps(args)], capture_output=True, text=True)
    if out.returncode != 0:
        errors = [line for line in out.stderr.splitlines() if line.startswith("Error:")]
        raise RuntimeError(errors[0] if errors else out.stderr)
    return json.loads(out.stdout)


def schema(name):
    return json.loads((ROOT / "standard" / name).read_text())


@needs_node
@pytest.mark.parametrize("name", list(COUNTS))
def test_blank_form_is_valid_and_scores_zero(name):
    report = js("C.assemble(a[0], {}, [{citation: 'A study'}])", schema(name))
    errors, summary = check(report)
    assert errors == []
    assert summary["total"] == COUNTS[name] and summary["reported"] == 0
    assert js("C.score(a[0])", report)["total"] == COUNTS[name]


@needs_node
@pytest.mark.parametrize("name", list(COUNTS))
def test_fully_answered_form_is_valid_and_scores_one(name):
    s = schema(name)
    answers = {}
    for f in js("C.fields(a[0])", s):
        if f["kind"] == "numeric":
            answers[f["path"]] = {"value": "12.5", "unit": "kg", "uncertainty": "0.5", "basis": "wet", "locator": "Table 1"}
        elif f["kind"] == "text":
            answers[f["path"]] = {"text": "As described", "locator": "p. 3"}
        else:
            answers[f["path"]] = "A name"
    report = js("C.assemble(a[0], a[1], [{citation: 'A study', doi: '10.1000/x'}])", s, answers)
    errors, summary = check(report, strict=True)
    assert errors == []
    assert summary["completeness"] == 1.0
    got = js("C.score(a[0])", report)
    assert (got["reported"], got["total"], got["completeness"]) == (summary["reported"], summary["total"], 1.0)


@needs_node
def test_partial_form_scores_like_python_and_renders_table():
    s = schema("ras.schema.json")
    answers = {"feed.feed_rate": {"value": "2", "unit": "kg/day"}, "stock.species": {"text": "Oreochromis niloticus | Nile tilapia"}}
    report = js("C.assemble(a[0], a[1], [{citation: 'A study'}])", s, answers)
    errors, summary = check(report)
    assert errors == [] and summary["reported"] == 2
    got = js("C.score(a[0])", report)
    assert got["missing"] == [list(m) for m in summary["missing"]]
    table = js("C.markdown(a[0])", report)
    assert "| feed | feed rate | 2 kg/day |" in table
    assert "Nile tilapia" in table and "\\|" in table
    assert table.strip().endswith("2 of 33 items reported (6 percent).")


@needs_node
@pytest.mark.parametrize("answers, sources, message", [
    ({"feed.feed_rate": {"value": "2"}}, [{"citation": "x"}], "unit is required"),
    ({"feed.feed_rate": {"value": "two", "unit": "kg"}}, [{"citation": "x"}], "not a number"),
    ({"feed.feed_rate": {"value": "2", "unit": "kg", "uncertainty": "-1"}}, [{"citation": "x"}], "non-negative"),
    ({}, [{"citation": " "}], "source citation is required"),
])
def test_bad_answers_are_rejected(answers, sources, message):
    with pytest.raises(RuntimeError, match=message):
        js("C.assemble(a[0], a[1], a[2])", schema("ras.schema.json"), answers, sources)


def test_committed_page_is_current(tmp_path):
    out = tmp_path / "checklist.html"
    build(out)
    assert out.read_text() == (ROOT / "docs" / "checklist.html").read_text()
    assert len(SCHEMAS) == 4


def test_citation_line_uses_full_name_and_version():
    line = citation()
    assert line.startswith("Souza, Cameron. 2026.") and "version 0.1.0" in line


def _copy_data(tmp_path):
    for name in ("measurements.csv", "sources.csv"):
        (tmp_path / name).write_text((ROOT / "data" / name).read_text())
    return tmp_path


def test_verify_marks_only_confirmed_rows(tmp_path):
    data = _copy_data(tmp_path)
    answers = iter(["y", "n", "source says 150", "s", "q"])
    counts = verify.run(data, ask=lambda prompt: next(answers), say=lambda line: None)
    assert counts == {"checked": 1, "flagged": 1, "skipped": 1}
    rows = list(csv.DictReader(open(data / "measurements.csv", newline="")))
    original = list(csv.DictReader(open(ROOT / "data" / "measurements.csv", newline="")))
    assert rows[0]["verification"] == "human_checked"
    assert "human check disagrees: source says 150" in rows[1]["notes"] and rows[1]["verification"] == original[1]["verification"]
    assert rows[2:] == original[2:]
    assert [r["value"] for r in rows] == [r["value"] for r in original]


def test_verify_source_filter(tmp_path):
    data = _copy_data(tmp_path)
    rows = list(csv.DictReader(open(data / "measurements.csv", newline="")))
    assert all(r["source_id"] == "S001" for r in verify.pending(rows, "S001"))
    assert len(verify.pending(rows)) == len(rows)


@needs_node
def test_portal_script_parses(tmp_path):
    """The embedded portal script must be valid JavaScript."""
    import re
    page = (ROOT / "docs" / "index.html").read_text()
    scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
    assert len(scripts) == 1
    path = tmp_path / "portal.js"
    path.write_text(scripts[0])
    out = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
