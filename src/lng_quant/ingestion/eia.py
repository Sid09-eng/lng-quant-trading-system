"""Ingestion entry point for EIA Henry Hub daily observations."""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable, Sequence
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from lng_quant.config import EIASettings, load_eia_settings
from lng_quant.data.storage import write_bronze_parquet, write_raw_response
from lng_quant.data.validation import normalise_eia_records


class EIAResponseError(RuntimeError):
    """Raised when EIA returns an unusable HTTP or JSON response."""


def fetch_henry_hub(
    settings: EIASettings,
    *,
    start: date,
    end: date,
    client: httpx.Client | None = None,
) -> tuple[dict[str, Any], dict[str, str], bytes]:
    """Fetch the configured daily Henry Hub series for an inclusive date range."""
    if start > end:
        raise ValueError("start date must not be after end date.")
    url = f"{settings.api_base_url.rstrip('/')}/{settings.route.lstrip('/')}"
    parameters = {
        "api_key": settings.api_key,
        "frequency": "daily",
        "data[0]": "value",
        "facets[series][]": settings.series_id,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "offset": "0",
        "length": "5000",
    }
    owns_client = client is None
    active_client = client or httpx.Client(timeout=30.0, follow_redirects=True)
    try:
        response = active_client.get(url, params=parameters)
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, json.JSONDecodeError) as error:
        raise EIAResponseError(f"EIA request failed: {error}") from error
    finally:
        if owns_client:
            active_client.close()

    if not isinstance(payload, dict):
        raise EIAResponseError("EIA response must be a JSON object.")
    return payload, parameters, response.content


def extract_eia_data(payload: dict[str, Any]) -> list[dict[str, object]]:
    """Extract records from the documented EIA v2 response envelope."""
    response = payload.get("response")
    if not isinstance(response, dict):
        raise EIAResponseError("EIA response does not contain a response object.")
    data = response.get("data")
    if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
        raise EIAResponseError("EIA response does not contain a list of data records.")
    return data


def run_ingestion(
    settings: EIASettings,
    *,
    start: date,
    end: date,
    retrieved_at: datetime | None = None,
    client: httpx.Client | None = None,
) -> dict[str, Path]:
    """Run the complete Week 1 pipeline and return created artifact paths."""
    timestamp = retrieved_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        raise ValueError("retrieved_at must be timezone-aware.")

    payload, request_parameters, raw_response_bytes = fetch_henry_hub(
        settings, start=start, end=end, client=client
    )
    raw_response, request_manifest = write_raw_response(
        data_dir=settings.data_dir,
        raw_response_bytes=raw_response_bytes,
        request_parameters=request_parameters,
        retrieved_at=timestamp,
    )
    observations = normalise_eia_records(
        extract_eia_data(payload),
        start=start,
        end=end,
        retrieved_at=timestamp,
        series_id=settings.series_id,
        accepted_source_units=settings.accepted_source_units,
    )
    parquet = write_bronze_parquet(
        data_dir=settings.data_dir, observations=observations, retrieved_at=timestamp
    )
    return {"raw_response": raw_response, "request_manifest": request_manifest, "parquet": parquet}


def _parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest EIA Henry Hub daily observations.")
    parser.add_argument("--start", required=True, type=date.fromisoformat, help="Inclusive YYYY-MM-DD.")
    parser.add_argument("--end", required=True, type=date.fromisoformat, help="Inclusive YYYY-MM-DD.")
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    args = _parse_arguments(arguments)
    settings = load_eia_settings()
    artifacts = run_ingestion(settings, start=args.start, end=args.end)
    for name, artifact in artifacts.items():
        print(f"{name}: {artifact}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
