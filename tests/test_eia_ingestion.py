import hashlib
import json
from datetime import date, datetime, timezone
from pathlib import Path

import httpx
import pyarrow.parquet as pq
import pytest

from lng_quant.config import EIASettings
from lng_quant.data.contracts import MARKET_PRICE_SCHEMA
from lng_quant.ingestion.eia import EIAResponseError, fetch_henry_hub, run_ingestion

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "eia_henry_hub_response.json"
RETRIEVED_AT = datetime(2024, 1, 4, 12, 30, tzinfo=timezone.utc)


def fixture_payload() -> dict[str, object]:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def make_client(payload: dict[str, object]) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/natural-gas/pri/fut/data/")
        assert request.url.params["api_key"] == "test-key"
        assert request.url.params["facets[series][]"] == "RNGWHHD"
        assert request.url.params["start"] == "2024-01-01"
        assert request.url.params["end"] == "2024-01-31"
        return httpx.Response(200, json=payload)

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_run_ingestion_preserves_raw_response_and_writes_typed_parquet(tmp_path: Path) -> None:
    settings = EIASettings(api_key="test-key", data_dir=tmp_path / "data")
    with make_client(fixture_payload()) as client:
        artifacts = run_ingestion(
            settings,
            start=date(2024, 1, 1),
            end=date(2024, 1, 31),
            retrieved_at=RETRIEVED_AT,
            client=client,
        )

    raw_payload = json.loads(artifacts["raw_response"].read_text(encoding="utf-8"))
    manifest = json.loads(artifacts["request_manifest"].read_text(encoding="utf-8"))
    table = pq.read_table(artifacts["parquet"])

    assert raw_payload["synthetic_fixture"] is True
    assert "api_key" not in manifest["request_parameters"]
    assert manifest["response_sha256"] == hashlib.sha256(
        artifacts["raw_response"].read_bytes()
    ).hexdigest()
    assert table.schema == MARKET_PRICE_SCHEMA
    assert table.column("observation_date").to_pylist() == [date(2024, 1, 2), date(2024, 1, 3)]
    assert table.column("published_at").to_pylist() == [None, None]


def test_invalid_payload_is_preserved_but_does_not_create_parquet(tmp_path: Path) -> None:
    settings = EIASettings(api_key="test-key", data_dir=tmp_path / "data")
    bad_payload = fixture_payload()
    bad_payload["response"]["data"][0]["value"] = "not-a-price"  # type: ignore[index]

    with make_client(bad_payload) as client, pytest.raises(ValueError, match="not numeric"):
        run_ingestion(
            settings,
            start=date(2024, 1, 1),
            end=date(2024, 1, 31),
            retrieved_at=RETRIEVED_AT,
            client=client,
        )

    assert list((settings.data_dir / "raw").rglob("response.json"))
    assert not list((settings.data_dir / "bronze").rglob("*.parquet"))


def test_fetch_rejects_missing_eia_envelope(tmp_path: Path) -> None:
    settings = EIASettings(api_key="test-key", data_dir=tmp_path / "data")
    with make_client({"unexpected": []}) as client:
        payload, _, _ = fetch_henry_hub(
            settings, start=date(2024, 1, 1), end=date(2024, 1, 31), client=client
        )

    with pytest.raises(EIAResponseError, match="response object"):
        run_ingestion(
            settings,
            start=date(2024, 1, 1),
            end=date(2024, 1, 31),
            retrieved_at=RETRIEVED_AT,
            client=make_client(payload),
        )
