# Contributing records

1. Open an issue naming the source and the values it reports.
2. Add the source to `data/sources.csv` with a complete citation.
3. Add the facility, experiment, or crop if it is new.
4. Add one row per reported value to `data/measurements.csv`, with the section, table, figure, or page in `locator`.
5. Add a quantity to `data/quantities.csv` only when no existing one fits.
6. Run `python tools/validate.py`, `python tools/build_site.py`, and `pytest`.
7. Set `verification` to `human_checked` only after comparing the row with the source document yourself.

Rules:

- Record what the source states. Do not convert units, average, or infer.
- Prefer the primary publication. Mark values taken from reviews or reports in `notes`.
- Do not copy text from sources. The `locator` is enough to trace a value.
