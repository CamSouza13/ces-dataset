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

## Other system types

Three further draft checklists follow the same item format. A report names its checklist in a `standard` field, and the checker selects the schema from it.

| `standard` | Covers | Scored items | Schema | Template |
|---|---|---|---|---|
| `hydroponic` | a hydroponic or vertical farming experiment | 27 | `standard/hydroponic.schema.json` | `standard/templates/hydroponic.template.json` |
| `ras` | a recirculating aquaculture experiment | 33 | `standard/ras.schema.json` | `standard/templates/ras.template.json` |
| `aquaponic` | an aquaponic experiment | 27 | `standard/aquaponic.schema.json` | `standard/templates/aquaponic.template.json` |

The templates are valid reports with every item set to `not_reported`. Copy one and fill in what the study reports. No completed example is included for these three, because none has been compiled from a published study yet.

### `hydroponic`

| Field | Type |
|---|---|
| `system.name` | name |
| `system.institution` | name |
| `system.country` | name |
| `system.system_type` | text |
| `system.growing_area` | number |
| `system.solution_volume` | number |
| `environment.air_temperature` | text |
| `environment.relative_humidity` | text |
| `environment.carbon_dioxide` | number |
| `environment.photoperiod` | number |
| `environment.ppfd` | number |
| `environment.light_source` | text |
| `nutrient_solution.recipe` | text |
| `nutrient_solution.electrical_conductivity` | number |
| `nutrient_solution.ph` | number |
| `nutrient_solution.replacement_policy` | text |
| `nutrient_solution.water_source` | text |
| `crop.species_and_cultivar` | text |
| `crop.planting_density` | number |
| `crop.cycle_length` | number |
| `yield.fresh_yield` | number |
| `yield.dry_yield` | number |
| `yield.harvest_index` | number |
| `resources.water_use` | number |
| `resources.energy_use` | number |
| `resources.nutrient_use` | text |
| `methods.measurement_methods` | text |
| `methods.uncertainty_treatment` | text |
| `methods.replication` | text |
| `data_availability` | text |

### `ras`

| Field | Type |
|---|---|
| `system.name` | name |
| `system.institution` | name |
| `system.country` | name |
| `system.culture_volume` | number |
| `system.total_volume` | number |
| `system.water_exchange` | number |
| `stock.species` | text |
| `stock.stocking_density` | number |
| `stock.initial_weight` | number |
| `stock.final_weight` | number |
| `stock.mortality` | number |
| `feed.feed_rate` | number |
| `feed.protein_content` | number |
| `feed.feed_type` | text |
| `treatment.biofilter_type` | text |
| `treatment.biofilter_media` | text |
| `treatment.media_volume` | number |
| `treatment.solids_removal` | text |
| `treatment.oxygenation` | text |
| `water_quality.temperature` | number |
| `water_quality.total_ammonia_nitrogen` | number |
| `water_quality.nitrite_nitrogen` | number |
| `water_quality.nitrate_nitrogen` | number |
| `water_quality.dissolved_oxygen` | number |
| `water_quality.ph` | number |
| `water_quality.alkalinity` | number |
| `water_quality.carbon_dioxide` | number |
| `performance.duration` | number |
| `performance.feed_conversion_ratio` | number |
| `performance.specific_growth_rate` | number |
| `resources.energy_use` | number |
| `resources.water_use` | number |
| `methods.measurement_methods` | text |
| `methods.uncertainty_treatment` | text |
| `methods.replication` | text |
| `data_availability` | text |

### `aquaponic`

| Field | Type |
|---|---|
| `system.name` | name |
| `system.institution` | name |
| `system.country` | name |
| `system.coupling` | text |
| `system.fish_volume` | number |
| `system.plant_area` | number |
| `system.hydroponic_type` | text |
| `fish.species` | text |
| `fish.stocking_density` | number |
| `fish.feed_rate` | number |
| `fish.protein_content` | number |
| `fish.feed_conversion_ratio` | number |
| `plants.species_and_cultivar` | text |
| `plants.planting_density` | number |
| `plants.yield` | number |
| `coupling_metrics.feed_per_plant_area` | number |
| `coupling_metrics.water_exchange` | number |
| `coupling_metrics.nutrient_supplementation` | text |
| `water_quality.total_ammonia_nitrogen` | number |
| `water_quality.nitrite_nitrogen` | number |
| `water_quality.nitrate_nitrogen` | number |
| `water_quality.ph` | number |
| `water_quality.dissolved_oxygen` | number |
| `water_quality.electrical_conductivity` | number |
| `nutrient_budget.nitrogen` | text |
| `nutrient_budget.phosphorus` | text |
| `methods.measurement_methods` | text |
| `methods.uncertainty_treatment` | text |
| `methods.replication` | text |
| `data_availability` | text |

## Open questions for reviewers

1. Should the leak rate be mandatory rather than reportable as absent?
2. Should the mass inventories be structured tables instead of text?
3. Should element-level (C, N, P) budgets be a required item or an extension?
