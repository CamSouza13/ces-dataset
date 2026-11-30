# Closed ecological system experiment dataset

Source-tracked tables of facility attributes and experiment results from closed ecological system and bioregenerative life support studies.

Status: scaffold with seed records. The schema, controlled vocabulary, and validator are complete. The data cover 6 facilities, 3 experiments, and 17 measurements from 3 sources. All 17 measurements were read from the sources by an automated tool on 2026-11-29. Sixteen were confirmed by a second independent automated read and are marked `machine_verified`. One (the Biosphere 2 peak energy input) has a single read and stays `machine_extracted`. None has been checked by a person against the source document. Complete that check before citing the values.

## Tables

| File | One row per | Key |
|---|---|---|
| `data/sources.csv` | publication or web source | `source_id` |
| `data/facilities.csv` | physical facility | `facility_id` |
| `data/experiments.csv` | closure experiment or test | `experiment_id` |
| `data/quantities.csv` | measurable quantity and its allowed units | `quantity` |
| `data/measurements.csv` | reported value | `measurement_id` |

Every facility, experiment, and measurement row carries a `source_id` and a `locator` (section, table, figure, or page) so that each value can be traced.

### `measurements.csv` fields

- `entity_type`, `entity_id`: the facility or experiment the value describes.
- `quantity`, `value`, `unit`: the unit must be listed for that quantity in `quantities.csv`.
- `basis`: averaging or normalization basis, when the source gives one.
- `verification`: `machine_extracted` (one automated read), `machine_verified` (two independent automated reads agree), `human_checked`, or `author_confirmed`.
- `extracted_on`: ISO date of extraction.

### `sources.csv` fields

- `source_type`: `primary`, `review`, `perspective`, `encyclopedia`, `report`, `thesis`, or `dataset`.
- `bibliographic_status`: `complete` or `doi_only`. All three seed sources are `complete`.

## Validate

```
python tools/validate.py
pytest
```

The validator needs only the Python standard library. It checks headers, required fields, identifier formats, referential integrity, units against the vocabulary, numeric values, and dates. It warns about incomplete citations and unchecked records.

## Adding records

1. Add the source to `sources.csv`.
2. Add the facility and experiment if they are new.
3. Add a quantity to `quantities.csv` if none fits. Keep the definition tied to how sources report it.
4. Add one measurement row per reported value, with its locator.
5. Run the validator.
6. Set `verification` to `human_checked` only after comparing the row with the source document.

Prefer primary sources. Record a value from a review or encyclopedia only until the primary source is located, and note that in `notes`.

## Coverage gaps

No flux or inventory data are recorded yet for BIOS-3, Biosphere 2, CEEF, the MELiSSA Pilot Plant, or the LMLSTP. Elemental inventories (C, N, P) are not yet in the vocabulary. Lunar Palace 365 is recorded from version 1 of its preprint, and any later peer-reviewed version has not been checked.

## License

Tools: MIT. A data license has not been set. CC BY 4.0 is the usual choice for a citable data release.
