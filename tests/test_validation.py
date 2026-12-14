from datetime import date, datetime, timezone

import pytest

from lng_quant.data.validation import DataValidationError, normalise_eia_records

RETRIEVED_AT = datetime(2024, 1, 4, 12, 30, tzinfo=timezone.utc)
RANGE = {"start": date(2024, 1, 1), "end": date(2024, 1, 31), "retrieved_at": RETRIEVED_AT}


def valid_record(**overrides: object) -> dict[str, object]:
    record: dict[str, object] = {
        "period": "2024-01-02",
        "series": "RNGWHHD",
        "units": "Dollars per Million Btu",
        "value": "2.71",
    }
    record.update(overrides)
    return record


def test_normalises_and_sorts_valid_records() -> None:
    observations = normalise_eia_records(
        [valid_record(period="2024-01-03"), valid_record(period="2024-01-02")], **RANGE
    )

    assert [item.observation_date.isoformat() for item in observations] == ["2024-01-02", "2024-01-03"]
    assert observations[0].price.as_tuple().exponent == -6
    assert observations[0].currency == "USD"
    assert observations[0].unit == "USD/MMBtu"
    assert observations[0].published_at is None


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"period": "02-01-2024"}, "invalid period"),
        ({"value": None}, "missing or invalid"),
        ({"value": "NaN"}, "finite and strictly positive"),
        ({"value": "0"}, "finite and strictly positive"),
        ({"units": "EUR/MWh"}, "unsupported EIA unit"),
        ({"series": "OTHER"}, "expected series"),
    ],
)
def test_rejects_malformed_or_incompatible_records(overrides: dict[str, object], message: str) -> None:
    with pytest.raises(DataValidationError, match=message):
        normalise_eia_records([valid_record(**overrides)], **RANGE)


def test_rejects_duplicate_observation_dates() -> None:
    with pytest.raises(DataValidationError, match="duplicate HENRY_HUB"):
        normalise_eia_records([valid_record(), valid_record()], **RANGE)


def test_rejects_dates_outside_requested_range() -> None:
    with pytest.raises(DataValidationError, match="outside requested range"):
        normalise_eia_records([valid_record(period="2024-02-01")], **RANGE)
