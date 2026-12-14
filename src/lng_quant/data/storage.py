"""Local immutable raw storage and typed Parquet output."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from lng_quant.data.contracts import MARKET_PRICE_SCHEMA, MarketPriceObservation


def write_raw_response(
    *,
    data_dir: Path,
    raw_response_bytes: bytes,
    request_parameters: dict[str, str],
    retrieved_at: datetime,
) -> tuple[Path, Path]:
    """Persist exact response bytes and a redacted, checksummed request manifest."""
    run_dir = _run_directory(data_dir / "raw" / "eia" / "henry_hub", retrieved_at)
    response_path = run_dir / "response.json"
    response_path.write_bytes(raw_response_bytes)

    manifest = {
        "source": "EIA",
        "series_id": "RNGWHHD",
        "retrieved_at": _isoformat_utc(retrieved_at),
        "response_sha256": hashlib.sha256(raw_response_bytes).hexdigest(),
        "request_parameters": {
            name: value for name, value in request_parameters.items() if name.lower() != "api_key"
        },
    }
    manifest_path = run_dir / "request_manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return response_path, manifest_path


def write_bronze_parquet(
    *, data_dir: Path, observations: list[MarketPriceObservation], retrieved_at: datetime
) -> Path:
    """Write validated observations using the schema that downstream code consumes."""
    run_dir = _run_directory(data_dir / "bronze" / "eia" / "henry_hub", retrieved_at)
    output_path = run_dir / "market_prices.parquet"
    table = pa.Table.from_pylist(
        [observation.to_record() for observation in observations], schema=MARKET_PRICE_SCHEMA
    )
    pq.write_table(table, output_path, compression="zstd")
    return output_path


def _run_directory(base_dir: Path, retrieved_at: datetime) -> Path:
    timestamp = _isoformat_utc(retrieved_at).replace(":", "-").replace("+00:00", "Z")
    # Do not use ``key=value`` path segments: PyArrow treats them as Hive
    # partitions, which would collide with the real retrieved_at column.
    run_dir = base_dir / f"run-{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=False)
    return run_dir


def _isoformat_utc(value: datetime) -> str:
    if value.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
