# Closed ecological system experiment dataset

Source-tracked tables of facility attributes and experiment results from closed ecological system and bioregenerative life support studies.

Status: scaffold with seed records. The data cover 7 facilities, 5 experiments, 5 crops, 6 processes, and 55 measurements from 11 sources. All values were read from the sources by an automated tool on 2026-11-29. Forty-one were confirmed by a second independent automated read (`machine_verified`). Fourteen have a single read (`machine_extracted`). None has been checked by a person against the source document. Complete that check before citing the values.

## Contents

| Path | Purpose |
|---|---|
| `data/` | The dataset: six CSV tables |
| `tools/validate.py` | Integrity checks for the tables |
| `tools/build_site.py` | Builds the static data portal in `docs/index.html` |
| `standard/` | Draft minimum-information checklists for closed ecological system, hydroponic, recirculating aquaculture, and aquaponic experiments, with JSON Schemas |
| `tools/check_report.py` | Validates and scores a MI-CES report |

## Tables

| File | One row per | Key |
|---|---|---|
| `data/sources.csv` | publication or web source | `source_id` |
| `data/facilities.csv` | physical facility | `facility_id` |
| `data/experiments.csv` | closure experiment or test | `experiment_id` |
| `data/crops.csv` | crop species | `crop_id` |
| `data/processes.csv` | process or reference solution, such as fish respiration or a nutrient recipe | `process_id` |
| `data/quantities.csv` | measurable quantity and its allowed units | `quantity` |
| `data/measurements.csv` | reported value | `measurement_id` |

Every facility, experiment, and measurement row carries a `source_id` and a `locator` (section, table, figure, or page) so that each value can be traced.

### `measurements.csv` fields

- `entity_type`, `entity_id`: the facility, experiment, crop, or process the value describes.
- `quantity`, `value`, `unit`: the unit must be listed for that quantity in `quantities.csv`.
- `basis`: averaging or normalization basis, when the source gives one.
- `verification`: `machine_extracted` (one automated read), `machine_verified` (two independent automated reads agree), `human_checked`, or `author_confirmed`.
- `extracted_on`: ISO date of extraction.

### `sources.csv` fields

- `source_type`: `primary`, `review`, `perspective`, `encyclopedia`, `report`, `thesis`, `dataset`, or `presentation`.
- `bibliographic_status`: `complete`, `incomplete` (author list not confirmed), or `doi_only`. All eleven seed sources are `complete`.

## Validate

```
python tools/validate.py
python tools/build_site.py
pytest
```

The validator and site builder need only the Python standard library. The report checker and its tests need `jsonschema`. It checks headers, required fields, identifier formats, referential integrity, units against the vocabulary, numeric values, and dates. It warns about incomplete citations and unchecked records.

## Data portal

`docs/index.html` is a single self-contained page with search and filters over every measurement. Open it locally, or serve it with GitHub Pages from the `docs/` folder once the repository is public.

The portal has two download buttons: the rows currently shown as CSV, and all tables as JSON. It prints a citation line built from `CITATION.cff`.

## Reporting checklist tool

`docs/checklist.html` is a form for the four draft checklists. It scores completeness as the form is filled, exports a JSON record that validates against the schemas, and writes a Markdown table for a supplement. Rebuild it with `python tools/build_checklist.py`. The logic is in `docs/checklist.js` and is tested against `tools/check_report.py`.

## Recording a human check

```
python tools/verify.py --source S001
```

The script shows each unchecked value with its source and locator and asks whether it matches. Answering `y` marks the row `human_checked`. Answering `n` leaves the value alone and adds a note. Only a person who has read the source should run it.

## Archiving

`.zenodo.json` holds the metadata Zenodo reads when a GitHub release is archived. No DOI has been minted.

## Adding records

See `CONTRIBUTING.md` for the full rules.


1. Add the source to `sources.csv`.
2. Add the facility and experiment if they are new.
3. Add a quantity to `quantities.csv` if none fits. Keep the definition tied to how sources report it.
4. Add one measurement row per reported value, with its locator.
5. Run the validator.
6. Set `verification` to `human_checked` only after comparing the row with the source document.

Prefer primary sources. Record a value from a review or encyclopedia only until the primary source is located, and note that in `notes`.

## Coverage gaps

No flux or inventory data are recorded yet for Biosphere 2, CEEF, the MELiSSA Pilot Plant, or the LMLSTP. BIOS-3 has one facility value and one experiment. Elemental inventories (C, N, P) are not yet in the vocabulary. Lunar Palace 365 is recorded from version 1 of its preprint, and any later peer-reviewed version has not been checked.

## License

Tools: MIT. A data license has not been set. CC BY 4.0 is the usual choice for a citable data release.
