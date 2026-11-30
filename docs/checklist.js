/* Reporting checklist logic. Builds a report document from form answers,
   scores its completeness, and renders a supplement table.
   Tested against tools/check_report.py (tests/test_checklist_tool.py). */
(function (root) {
  "use strict";
  var META = ["standard", "standard_version", "sources"];

  function kindOf(prop) {
    var ref = prop.$ref || "";
    if (ref.slice(-12) === "numeric_item") return "numeric";
    if (ref.slice(-9) === "text_item") return "text";
    if (prop.type === "string") return "string";
    return null;
  }

  /* Every field of a schema in document order: {path, section, key, kind}. */
  function fields(schema) {
    var out = [];
    Object.keys(schema.properties).forEach(function (section) {
      if (META.indexOf(section) >= 0) return;
      var node = schema.properties[section], k = kindOf(node);
      if (k) { out.push({ path: section, section: section, key: null, kind: k }); return; }
      Object.keys(node.properties).forEach(function (key) {
        var kk = kindOf(node.properties[key]);
        if (!kk) throw new Error("unsupported schema node at " + section + "." + key);
        out.push({ path: section + "." + key, section: section, key: key, kind: kk });
      });
    });
    return out;
  }

  function clean(s) { return s === undefined || s === null ? "" : String(s).trim(); }

  function item(field, a) {
    a = a || {};
    var out, extras = field.kind === "numeric" ? ["method", "basis", "locator"] : ["locator"];
    if (field.kind === "numeric") {
      var raw = clean(a.value), unit = clean(a.unit);
      if (raw === "") return { status: "not_reported" };
      var value = Number(raw);
      if (!isFinite(value)) throw new Error(field.path + ": value is not a number");
      if (unit === "") throw new Error(field.path + ": a unit is required with a value");
      out = { status: "reported", value: value, unit: unit };
      if (clean(a.uncertainty) !== "") {
        var u = Number(a.uncertainty);
        if (!isFinite(u) || u < 0) throw new Error(field.path + ": uncertainty must be a non-negative number");
        out.uncertainty = u;
      }
    } else {
      if (clean(a.text) === "") return { status: "not_reported" };
      out = { status: "reported", text: clean(a.text) };
    }
    extras.forEach(function (k) { if (clean(a[k]) !== "") out[k] = clean(a[k]); });
    return out;
  }

  /* answers: {path: {value, unit, uncertainty, method, basis, locator} | {text, locator} | "string"}.
     sources: [{citation, doi, url}]. Unanswered items are marked not_reported. */
  function assemble(schema, answers, sources) {
    answers = answers || {};
    var report = {};
    if (schema.properties.standard) report.standard = schema.properties.standard.const;
    report.standard_version = schema.properties.standard_version.const;
    var src = (sources || []).map(function (s) {
      var o = { citation: clean(s.citation) };
      if (clean(s.doi)) o.doi = clean(s.doi);
      if (clean(s.url)) o.url = clean(s.url);
      return o;
    }).filter(function (s) { return s.citation !== ""; });
    if (!src.length) throw new Error("at least one source citation is required");
    report.sources = src;
    fields(schema).forEach(function (f) {
      var v = f.kind === "string" ? (clean(answers[f.path]) || "Not stated") : item(f, answers[f.path]);
      if (f.key === null) report[f.section] = v;
      else { if (!report[f.section]) report[f.section] = {}; report[f.section][f.key] = v; }
    });
    return report;
  }

  function walk(node, path, out) {
    if (node && typeof node === "object" && !Array.isArray(node)) {
      if ("status" in node) { out.push([path, node]); return; }
      Object.keys(node).forEach(function (k) { walk(node[k], path ? path + "." + k : k, out); });
    }
  }

  function score(report) {
    var body = {}, items = [], counts = { reported: 0, not_reported: 0, not_extracted: 0 }, missing = [];
    Object.keys(report).forEach(function (k) { if (META.indexOf(k) < 0) body[k] = report[k]; });
    walk(body, "", items);
    items.forEach(function (p) {
      if (p[1].status in counts) counts[p[1].status] += 1;
      if (p[1].status !== "reported") missing.push([p[0], p[1].status]);
    });
    return { total: items.length, reported: counts.reported, not_reported: counts.not_reported,
      not_extracted: counts.not_extracted, completeness: items.length ? counts.reported / items.length : 0, missing: missing };
  }

  function label(s) { return s.replace(/_/g, " "); }
  function cell(s) { return String(s).replace(/\|/g, "\\|").replace(/\s+/g, " "); }

  function markdown(report) {
    var body = {}, items = [], s = score(report);
    Object.keys(report).forEach(function (k) { if (META.indexOf(k) < 0) body[k] = report[k]; });
    walk(body, "", items);
    var lines = ["| Section | Item | Reported value | Where |", "|---|---|---|---|"];
    items.forEach(function (p) {
      var parts = p[0].split("."), it = p[1], v;
      if (it.status !== "reported") v = label(it.status);
      else if ("value" in it) v = it.value + " " + it.unit + ("uncertainty" in it ? " (± " + it.uncertainty + ")" : "") + (it.basis ? ", " + it.basis : "");
      else v = it.text;
      lines.push("| " + cell(label(parts[0])) + " | " + cell(label(parts[1] || parts[0])) + " | " + cell(v) + " | " + cell(it.locator || "") + " |");
    });
    lines.push("");
    lines.push(s.reported + " of " + s.total + " items reported (" + Math.round(100 * s.completeness) + " percent).");
    return lines.join("\n");
  }

  var api = { fields: fields, assemble: assemble, score: score, markdown: markdown, label: label };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.Checklist = api;
})(typeof self !== "undefined" ? self : this);
