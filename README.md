# LNG Quant

LNG Quant is a reproducible research simulator for LNG market intelligence and later cargo-allocation analysis. It is not a live trading or execution system.

## Week 1 scope

This initial release ingests the EIA Henry Hub daily series, preserves the original response, validates it, and writes a typed Parquet dataset. Forecasting, arbitrage, optimisation, risk analysis, databases and dashboards are intentionally deferred.

## Setup

Requires Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
# Equivalent convenience command: python -m pip install -r requirements.txt
cp .env.example .env
```

Set `EIA_API_KEY` in `.env`, then export it into your shell. The EIA API key is free but must never be committed.

```bash
set -a
source .env
set +a
lng-quant-eia --start 2024-01-01 --end 2024-01-31
```

The command writes a timestamped raw JSON response and redacted request manifest under `data/raw/eia/henry_hub/`, then writes a normalised Parquet file under `data/bronze/eia/henry_hub/`.

## Tests

```bash
pytest
```

Tests use synthetic, local fixtures and mocked HTTP. They do not call EIA or require a key.

## Data provenance

The configured source is EIA's daily `RNGWHHD` Henry Hub series. The ingestion output keeps the benchmark, source series identifier, observation date, currency, unit and retrieval timestamp. `published_at` remains null until a source supplies a valid publication time.

See [the implementation plan](docs/implementation_plan.md), [data dictionary](docs/data_dictionary.md), and [market glossary](research/market_glossary.md).
