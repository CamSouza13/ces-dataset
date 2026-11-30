#!/usr/bin/env python3
"""Build the static data portal (docs/index.html) from the CSV tables.

Usage: python tools/build_site.py [data_dir] [output_file]

The page is a single self-contained HTML file with the data embedded. It has
no external dependencies and can be served by GitHub Pages from /docs.
"""
from __future__ import annotations

import csv
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLES = ("sources", "facilities", "experiments", "crops", "processes", "quantities", "measurements")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Closed ecological system experiment dataset</title>
<style>
  :root { color-scheme: light dark; }
  body { font: 15px/1.5 system-ui, sans-serif; margin: 0 auto; max-width: 1100px; padding: 24px 16px 64px; }
  h1 { font-size: 1.5rem; margin: 0 0 4px; }
  h2 { font-size: 1.1rem; margin: 32px 0 8px; }
  p.note { border-left: 3px solid currentColor; padding: 6px 12px; margin: 16px 0; opacity: .85; }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; margin: 16px 0 8px; }
  input, select, button { font: inherit; padding: 6px 8px; }
  input[type=search] { flex: 1 1 260px; }
  .wrap { overflow-x: auto; }
  table { border-collapse: collapse; width: 100%; font-size: 14px; }
  th, td { text-align: left; padding: 6px 10px; border-bottom: 1px solid rgba(128,128,128,.35); vertical-align: top; }
  th { white-space: nowrap; }
  td.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .tag { border: 1px solid currentColor; border-radius: 3px; padding: 0 5px; font-size: 12px; white-space: nowrap; }
  ol.sources li { margin-bottom: 8px; }
  footer { margin-top: 40px; font-size: 13px; opacity: .8; }
</style>
</head>
<body>
<h1>Closed ecological system experiment dataset</h1>
<div id="summary"></div>
<p class="note">__NOTE__</p>
<div class="controls">
  <input type="search" id="q" placeholder="Search facility, experiment, crop, process, quantity" aria-label="Search">
  <select id="etype" aria-label="Entity type"><option value="">All entity types</option></select>
  <select id="quantity" aria-label="Quantity"><option value="">All quantities</option></select>
  <select id="verif" aria-label="Verification"><option value="">Any verification</option></select>
</div>
<div id="count"></div>
<div class="controls"><button id="dlcsv">Download shown rows (CSV)</button><button id="dljson">Download all tables (JSON)</button><a href="checklist.html">Reporting checklist tool</a></div>
<div class="wrap"><table>
<thead><tr><th>ID</th><th>Entity</th><th>Quantity</th><th>Value</th><th>Unit</th><th>Basis</th><th>Source</th><th>Locator</th><th>Verification</th></tr></thead>
<tbody id="rows"></tbody></table></div>
<h2>Sources</h2>
<ol class="sources" id="sources"></ol>
<h2>How to cite</h2>
<p>__CITE__</p>
<p>Cite the original source of any value used, listed above, together with the dataset.</p>
<footer>Built __BUILT__ from the CSV tables in <code>data/</code>.</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
const names = {};
for (const f of D.facilities) names["facility:" + f.facility_id] = f.name;
for (const e of D.experiments) names["experiment:" + e.experiment_id] = e.name;
for (const c of D.crops) names["crop:" + c.crop_id] = c.common_name + " (" + c.scientific_name + ")";
for (const p of D.processes) names["process:" + p.process_id] = p.name;
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function fill(id, values) {
  const el = document.getElementById(id);
  for (const v of [...new Set(values)].sort()) { const o = document.createElement("option"); o.value = v; o.textContent = v; el.appendChild(o); }
}
fill("etype", D.measurements.map(m => m.entity_type));
fill("quantity", D.measurements.map(m => m.quantity));
fill("verif", D.measurements.map(m => m.verification));
document.getElementById("summary").textContent =
  D.measurements.length + " measurements, " + D.facilities.length + " facilities, " + D.experiments.length +
  " experiments, " + D.crops.length + " crops, " + D.processes.length + " processes, " + D.sources.length + " sources.";
let shown = [];
function download(name, text, type) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], {type}));
  a.download = name; a.click();
}
function toCSV(rows) {
  if (!rows.length) return "";
  const cols = Object.keys(rows[0]);
  const q = v => /[",\\n]/.test(v) ? '"' + String(v).replace(/"/g, '""') + '"' : v;
  return [cols.join(","), ...rows.map(r => cols.map(c => q(r[c])).join(","))].join("\\n") + "\\n";
}
function render() {
  const q = document.getElementById("q").value.trim().toLowerCase();
  const et = document.getElementById("etype").value, qu = document.getElementById("quantity").value, ve = document.getElementById("verif").value;
  const rows = D.measurements.filter(m => {
    const name = names[m.entity_type + ":" + m.entity_id] || m.entity_id;
    const hay = (name + " " + m.quantity + " " + m.unit + " " + m.basis + " " + m.source_id + " " + m.notes).toLowerCase();
    return (!q || hay.includes(q)) && (!et || m.entity_type === et) && (!qu || m.quantity === qu) && (!ve || m.verification === ve);
  });
  shown = rows;
  document.getElementById("count").textContent = rows.length + " of " + D.measurements.length + " shown";
  document.getElementById("rows").innerHTML = rows.map(m =>
    "<tr><td>" + esc(m.measurement_id) + "</td><td>" + esc(names[m.entity_type + ":" + m.entity_id] || m.entity_id) +
    "</td><td>" + esc(m.quantity) + '</td><td class="num">' + esc(m.value) + "</td><td>" + esc(m.unit) + "</td><td>" + esc(m.basis) +
    '</td><td><a href="#' + esc(m.source_id) + '">' + esc(m.source_id) + "</a></td><td>" + esc(m.locator) +
    '</td><td><span class="tag">' + esc(m.verification) + "</span></td></tr>").join("");
}
for (const id of ["q", "etype", "quantity", "verif"]) document.getElementById(id).addEventListener("input", render);
document.getElementById("sources").innerHTML = D.sources.map(s => {
  const link = s.doi ? "https://doi.org/" + s.doi : s.url;
  return '<li id="' + esc(s.source_id) + '"><strong>' + esc(s.source_id) + "</strong> " + esc(s.citation) + " (" + esc(s.year) + "). " +
    (link ? '<a href="' + esc(link) + '">' + esc(s.doi ? "doi:" + s.doi : "link") + "</a> " : "") +
    '<span class="tag">' + esc(s.source_type) + "</span></li>";
}).join("");
document.getElementById("dlcsv").addEventListener("click", () => download("ces-measurements.csv", toCSV(shown), "text/csv"));
document.getElementById("dljson").addEventListener("click", () => download("ces-dataset.json", JSON.stringify(D, null, 2), "application/json"));
render();
</script>
</body>
</html>
"""


def citation() -> str:
    """Citation line built from CITATION.cff."""
    meta = {}
    for line in (ROOT / "CITATION.cff").read_text(encoding="utf-8").splitlines():
        if ":" in line and not line.startswith((" ", "-")):
            key, value = line.split(":", 1)
            meta[key] = value.strip().strip('"')
    year = meta["date-released"][:4]
    return (f"Souza, Cameron. {year}. {meta['title']}, version {meta['version']}. "
            "https://github.com/CamSouza13/ces-dataset")


def load(data_dir: Path) -> dict[str, list[dict[str, str]]]:
    out = {}
    for name in TABLES:
        with open(data_dir / f"{name}.csv", newline="", encoding="utf-8") as fh:
            out[name] = list(csv.DictReader(fh))
    return out


def build(data_dir: Path, output: Path, built: str) -> dict[str, list[dict[str, str]]]:
    data = load(data_dir)
    human = sum(m["verification"] in ("human_checked", "author_confirmed") for m in data["measurements"])
    total = len(data["measurements"])
    note = (f"{human} of {total} measurements have been checked by a person against the source. "
            "The rest were extracted by automated reading. Check a value against its source before citing it.")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = PAGE.replace("__NOTE__", html.escape(note)).replace("__CITE__", html.escape(citation())).replace("__BUILT__", html.escape(built)).replace("__DATA__", payload)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")
    return data


def main(argv: list[str]) -> int:
    from datetime import date
    data_dir = Path(argv[1]) if len(argv) > 1 else ROOT / "data"
    output = Path(argv[2]) if len(argv) > 2 else ROOT / "docs" / "index.html"
    data = build(data_dir, output, date.today().isoformat())
    print(f"wrote {output} with {len(data['measurements'])} measurements")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
