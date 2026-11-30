# MI-CES: Minimum Information about a Closed Ecological System experiment

Draft 0.1, 2026-11-29. This is a proposal. No journal, agency, or research group has reviewed or adopted it.

## Purpose

Closure percentages and regeneration rates can only be compared across facilities when the system boundary, the closure definition, and the leak rate are stated. This checklist lists the items a report needs so that a reader can make that comparison. Each item is either reported with a value or explicitly marked `not_reported`.

## Checklist

| # | Item | Field | Type |
|---|---|---|---|
| 1 | Facility name, institution, country | `facility.name`, `.institution`, `.country` | text |
| 2 | Enclosed volume | `facility.enclosed_volume` | number |
| 3 | Floor area | `facility.floor_area` | number |
| 4 | Leak rate and how it was measured | `facility.leak_rate` | number with `method` |
| 5 | Atmosphere: pressure and composition setpoints | `facility.atmosphere` | text |
| 6 | Experiment duration and dates | `experiment.duration`, `.dates` | number, text |
| 7 | Crew size and rotation | `experiment.crew_size`, `.crew_rotation` | number, text |
| 8 | Closure value | `closure.value` | number |
| 9 | Closure definition: formula, system boundary, and what counts as resupply | `closure.definition` | text |
| 10 | Regeneration of oxygen, water, and food, each with its basis | `regeneration.*` | number with `basis` |
| 11 | Resupply inventory: masses imported, by category | `mass_inventory.resupply` | text |
| 12 | Export inventory: masses removed, by category | `mass_inventory.exports` | text |
| 13 | Biological components: planting area, species count, species list | `biological_components.*` | number, text |
| 14 | Measurement methods and treatment of uncertainty | `methods.*` | text |
| 15 | Data availability | `data_availability` | text |

## Item format

A reported number:

```json
{"status": "reported", "value": 98.2, "unit": "percent", "locator": "Section 3.6"}
```

Optional keys are `method`, `uncertainty`, `basis`, and `locator`. A reported text item uses `text` in place of `value` and `unit`.

An item the study does not report:

```json
{"status": "not_reported"}
```

A third status, `not_extracted`, is for records compiled by a third party from a publication. It means the compiler did not look for or could not confirm the item. Authors reporting their own experiment should not use it, and `--strict` rejects it.

## Check a report

```
python tools/check_report.py standard/examples/lunar-palace-365.json
python tools/check_report.py my_report.json --strict
```

The checker validates the file against `standard/report.schema.json` and prints a completeness score: the share of the checklist items that are reported. It requires the `jsonschema` package.

## Example

`standard/examples/lunar-palace-365.json` was compiled from the preprint by automated extraction. It reports 16 of 21 items. The other 5 are `not_reported`: calendar dates, the closure formula, export masses, treatment of uncertainty, and data availability. Those five judgments rest on one automated read of version 1 and should be confirmed by a person.

## Open questions for reviewers

1. Should the leak rate be mandatory rather than reportable as absent?
2. Should the mass inventories be structured tables instead of text?
3. Should element-level (C, N, P) budgets be a required item or an extension?
