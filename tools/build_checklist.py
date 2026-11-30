#!/usr/bin/env python3
"""Build the reporting checklist tool (docs/checklist.html).

Usage: python tools/build_checklist.py [output_file]

The page embeds the four schemas from standard/ and the logic in
docs/checklist.js, so it works offline and from GitHub Pages.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = (("ces", "Closed ecological system (MI-CES)", "report.schema.json"),
           ("hydroponic", "Hydroponic system", "hydroponic.schema.json"),
           ("ras", "Recirculating aquaculture system", "ras.schema.json"),
           ("aquaponic", "Aquaponic system", "aquaponic.schema.json"))

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Reporting checklist</title>
<style>
__CSS__fieldset{border:1px solid var(--line);border-radius:4px;margin:14px 0;padding:6px 14px 12px}legend{font-weight:600;padding:0 6px;text-transform:capitalize}
.item{display:grid;grid-template-columns:190px 1fr;gap:4px 12px;align-items:start;padding:7px 0;border-bottom:1px solid var(--soft)}
.item>span{font-size:14px;padding-top:6px;text-transform:capitalize}.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:6px}
#score{font-size:17px;font-weight:600;margin:14px 0 0}#md{min-height:220px}
</style></head><body><main>
<h1>Reporting checklist</h1>
<p class="lead">Fill in what a study reports. Blank items are recorded as not reported. The page scores completeness and exports a table for a supplement and a JSON record. Draft standard, version 0.1. Nothing is uploaded.</p>
<div class="grid"><div><label for="standard">System type</label><select id="standard"></select></div></div>
<h2>Sources</h2>
<div class="row"><input id="citation" placeholder="Citation of the study (required)" aria-label="Citation"><input id="doi" placeholder="DOI (optional)" aria-label="DOI"></div>
<form id="form"></form>
<p id="score" aria-live="polite"></p>
<div id="error" class="error" role="alert"></div>
<button id="json">Download JSON</button><button class="alt" id="copy">Copy table</button><button class="alt" id="print">Print</button>
<h2>Supplement table (Markdown)</h2>
<textarea id="md" readonly></textarea>
<p class="note">The JSON record validates against the schemas in <code>standard/</code> and can be checked with <code>tools/check_report.py</code>.</p>
</main>
<script id="schemas" type="application/json">__SCHEMAS__</script>
<script>__JS__</script>
<script>
(function () {
  "use strict";
  var S = JSON.parse(document.getElementById("schemas").textContent), $ = function (id) { return document.getElementById(id); };
  var sel = $("standard");
  S.forEach(function (s, i) { var o = document.createElement("option"); o.value = i; o.textContent = s.label; sel.appendChild(o); });
  function input(path, name, ph, type) { return '<input data-path="' + path + '" data-name="' + name + '" placeholder="' + ph + '" aria-label="' + path + " " + ph + '"' + (type ? ' type="' + type + '" step="any"' : "") + ">"; }
  function build() {
    var schema = S[sel.value].schema, html = "", current = null;
    Checklist.fields(schema).forEach(function (f) {
      if (f.section !== current) { if (current !== null) html += "</fieldset>"; html += "<fieldset><legend>" + Checklist.label(f.section) + "</legend>"; current = f.section; }
      html += '<div class="item"><span>' + Checklist.label(f.key || f.section) + '</span><div class="row">';
      if (f.kind === "numeric") html += input(f.path, "value", "value", "number") + input(f.path, "unit", "unit") + input(f.path, "uncertainty", "uncertainty", "number") + input(f.path, "basis", "basis") + input(f.path, "locator", "page or table");
      else if (f.kind === "text") html += input(f.path, "text", "as reported") + input(f.path, "locator", "page or table");
      else html += input(f.path, "string", "name");
      html += "</div></div>";
    });
    $("form").innerHTML = html + "</fieldset>"; update();
  }
  function collect() {
    var answers = {};
    document.querySelectorAll("#form input").forEach(function (el) {
      if (el.dataset.name === "string") answers[el.dataset.path] = el.value;
      else { (answers[el.dataset.path] = answers[el.dataset.path] || {})[el.dataset.name] = el.value; }
    });
    return Checklist.assemble(S[sel.value].schema, answers, [{ citation: $("citation").value, doi: $("doi").value }]);
  }
  var last = null;
  function update() {
    $("error").textContent = "";
    if (!$("citation").value.trim()) { last = null; $("score").textContent = "Enter the citation of the study to begin."; $("md").value = ""; return; }
    try {
      last = collect(); var s = Checklist.score(last);
      $("score").textContent = s.reported + " of " + s.total + " items reported (" + Math.round(100 * s.completeness) + " percent)";
      $("md").value = Checklist.markdown(last);
    } catch (e) { last = null; $("score").textContent = ""; $("md").value = ""; $("error").textContent = e.message; }
  }
  sel.addEventListener("change", build);
  $("form").addEventListener("input", update); $("citation").addEventListener("input", update); $("doi").addEventListener("input", update);
  $("json").addEventListener("click", function () {
    update(); if (!last) return;
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(last, null, 2)], { type: "application/json" }));
    a.download = "report-" + S[sel.value].key + ".json"; a.click();
  });
  $("copy").addEventListener("click", function () { $("md").select(); if (navigator.clipboard) navigator.clipboard.writeText($("md").value); });
  $("print").addEventListener("click", function () { window.print(); });
  build();
})();
</script></body></html>
"""

CSS = """:root{--fg:#1a1a1a;--mut:#5c5c5c;--line:#d0d0d0;--bg:#fff;--soft:#f4f4f2;--bad:#8a1c1c;--ok:#1d5b2e}
*{box-sizing:border-box}body{font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--fg);background:var(--bg);margin:0}
main{max-width:960px;margin:0 auto;padding:24px 20px 60px}h1{font-size:24px;margin:0 0 4px}h2{font-size:17px;margin:28px 0 8px}
p.lead{color:var(--mut);margin:0 0 18px}label{display:block;font-size:13px;color:var(--mut);margin:10px 0 3px}
input,select,textarea{font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:4px;width:100%;background:#fff;color:var(--fg)}
textarea{font:13px/1.4 ui-monospace,Menlo,Consolas,monospace;min-height:150px}
button{font:inherit;padding:7px 14px;border:1px solid var(--fg);border-radius:4px;background:var(--fg);color:#fff;cursor:pointer;margin:10px 8px 0 0}
button.alt{background:#fff;color:var(--fg)}table{border-collapse:collapse;width:100%;margin:8px 0;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:5px 10px;border-bottom:1px solid var(--line);font-size:14px}th{font-weight:600;background:var(--soft)}
td.num,th.num{text-align:right}.error{color:var(--bad);margin:10px 0;font-weight:600}.note{color:var(--mut);font-size:13px}
.warn{color:var(--bad)}.pass{color:var(--ok);font-weight:600}.fail{color:var(--bad);font-weight:600}
nav.tabs button{background:#fff;color:var(--fg);margin:0 6px 12px 0}nav.tabs button.on{background:var(--fg);color:#fff}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:0 16px}.hide{display:none}
@media print{button,nav.tabs,.noprint{display:none!important}main{padding:0}textarea{display:none}}
"""


def build(output: Path) -> None:
    schemas = [{"key": key, "label": label,
                "schema": json.loads((ROOT / "standard" / name).read_text(encoding="utf-8"))}
               for key, label, name in SCHEMAS]
    js = (ROOT / "docs" / "checklist.js").read_text(encoding="utf-8")
    page = (PAGE.replace("__CSS__", CSS)
            .replace("__SCHEMAS__", json.dumps(schemas, ensure_ascii=False).replace("</", "<\\/"))
            .replace("__JS__", js.replace("</", "<\\/")))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")


def main(argv: list[str]) -> int:
    output = Path(argv[1]) if len(argv) > 1 else ROOT / "docs" / "checklist.html"
    build(output)
    print(f"wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
