# Data layout

This repository separates generated data from source code.

- `raw/`: immutable EIA response JSON and a redacted request manifest.
- `bronze/`: typed, source-specific normalised Parquet output.
- `silver/`: future cleaned and aligned research data.
- `gold/`: future model features, targets and commercial metrics.

Generated data is ignored by Git. Every Week 1 run stores the EIA request metadata, retrieval time and SHA-256 checksum alongside the original response. A missing EIA publication timestamp remains missing; retrieval time is not substituted for it.
