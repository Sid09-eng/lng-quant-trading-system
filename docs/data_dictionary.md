# Week 1 data dictionary

| Field | Type | Meaning |
| --- | --- | --- |
| `benchmark` | string | Canonical benchmark name: `HENRY_HUB`. |
| `observation_date` | date | Date described by the market observation. |
| `price` | decimal(14,6) | Daily price in the canonical unit. |
| `currency` | string | `USD`. |
| `unit` | string | `USD/MMBtu`. |
| `source` | string | `EIA`. |
| `source_series_id` | string | EIA identifier: `RNGWHHD`. |
| `published_at` | timestamp UTC, nullable | Source publication time, when supplied by the source. |
| `retrieved_at` | timestamp UTC | Time this pipeline retrieved the response. |
