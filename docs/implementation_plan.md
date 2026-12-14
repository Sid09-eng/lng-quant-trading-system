# Week 1 implementation plan

## Goal

Create a reproducible, tested data foundation for the EIA Henry Hub market-price series. The pipeline is deliberately limited to ingestion, provenance, validation and Parquet storage.

## Data flow

`EIA API response -> immutable raw JSON + redacted request manifest -> strict validation -> typed bronze Parquet`

The raw response is written before normalisation so failed validation does not erase evidence of what was received. Generated data stays outside Git.

## Integrity rules

- `observation_date` must be an ISO calendar date within the requested inclusive range.
- Price must be finite and strictly positive, preserving compatibility with later log-return modelling.
- The source contract is EIA `RNGWHHD`, USD and USD/MMBtu. A unit supplied by the source must match an accepted source-unit alias.
- Duplicate `(benchmark, observation_date, source)` records are errors; the pipeline never silently deduplicates observations.
- `published_at` is nullable. `retrieved_at` records when this pipeline obtained data and is never used as a substitute publication timestamp.
- The request manifest deliberately excludes `api_key` and stores a SHA-256 checksum of the raw response.

## Deferred explicitly

PostgreSQL, additional sources, FX/unit conversion, weather and fundamentals, feature engineering, forecasting, commercial economics, optimisation, scenario risk, backtesting, APIs and the dashboard are outside Week 1.
