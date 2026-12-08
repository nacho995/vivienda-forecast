# vivienda-forecast

An ETL pipeline that ingests Madrid housing-market indicators from the Spanish
statistics office (INE) public API into SQLite, plus a small panel that reads
them back to show the year-over-year trend and a leading indicator.

## What it does

Config-driven Extract → Transform → Load, plus an analysis step:

- **`src/extract.py`** — fetches the monthly history (last 120 months) of each
  tracked series from the INE `DATOS_TABLA` API. Indicators are defined in one
  `INDICATORS` dict (table id + exact series name), so adding a new one is a
  single line. Current indicators: home sales (*compraventa*) and new mortgages,
  Madrid.
- **`src/transform.py`** — flattens each raw INE data point into a
  `period / year / month / value / ingested_at` row.
- **`src/load.py`** — stores every indicator in one `indicators` table with
  `UNIQUE (indicator, period)` and `INSERT OR IGNORE`, so several indicators
  share the table without colliding and re-runs stay idempotent.
- **`src/pipeline.py`** — loops over the configured indicators and runs the ETL
  for each.
- **`src/panel.py`** — reads the stored series and prints a panel: year-over-year
  change (last 12 months vs the previous 12) for sales and mortgages, with
  mortgages highlighted as a leading indicator, plus a month-by-month YoY table.

## Data-engineering ideas it demonstrates

- Config-driven ingestion — adding an indicator is one dict entry.
- A single, generic indicators table keyed by `(indicator, period)` instead of
  one table per series.
- Idempotent loading with a natural key + `INSERT OR IGNORE`.
- Not trusting source ordering — the INE returns points newest-first, so periods
  are sorted explicitly.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/pipeline.py   # build the database
python src/panel.py      # read it back as a panel
```

The database is written to `data/vivienda.db` (git-ignored — it is generated data).

## Stack

Python · requests · SQLite · INE tempus3 API
