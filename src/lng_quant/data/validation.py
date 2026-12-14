"""Validation for normalised EIA market-price observations."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from math import isfinite

from lng_quant.data.contracts import MarketPriceObservation


class DataValidationError(ValueError):
    """Raised when received source data cannot safely enter research storage."""


def normalise_eia_records(
    records: Iterable[dict[str, object]],
    *,
    start: date,
    end: date,
    retrieved_at: datetime,
    series_id: str = "RNGWHHD",
    accepted_source_units: frozenset[str] = frozenset(
        {"Dollars per Million Btu", "$/MMBtu", "USD/MMBtu"}
    ),
) -> list[MarketPriceObservation]:
    """Validate EIA records and return deterministic, canonical observations.

    The source API does not reliably provide a per-observation publication time,
    therefore this function keeps ``published_at`` null instead of inventing one.
    """
    if start > end:
        raise DataValidationError("start date must not be after end date.")
    if retrieved_at.tzinfo is None:
        raise DataValidationError("retrieved_at must be timezone-aware.")

    observations: list[MarketPriceObservation] = []
    errors: list[str] = []
    for index, record in enumerate(records):
        prefix = f"record {index}"
        try:
            period = _parse_date(record.get("period"), prefix)
            if not start <= period <= end:
                raise DataValidationError(
                    f"{prefix}: observation_date {period.isoformat()} is outside requested range "
                    f"{start.isoformat()} to {end.isoformat()}."
                )

            record_series = str(record.get("series", series_id)).strip()
            if record_series != series_id:
                raise DataValidationError(
                    f"{prefix}: expected series {series_id!r}, got {record_series!r}."
                )

            source_unit = record.get("units")
            if source_unit is not None and str(source_unit).strip() not in accepted_source_units:
                raise DataValidationError(
                    f"{prefix}: unsupported EIA unit {source_unit!r}."
                )

            observations.append(
                MarketPriceObservation(
                    benchmark="HENRY_HUB",
                    observation_date=period,
                    price=_parse_price(record.get("value"), prefix),
                    currency="USD",
                    unit="USD/MMBtu",
                    source="EIA",
                    source_series_id=series_id,
                    published_at=None,
                    retrieved_at=retrieved_at.astimezone(timezone.utc),
                )
            )
        except DataValidationError as error:
            errors.append(str(error))

    if errors:
        raise DataValidationError("EIA validation failed: " + " | ".join(errors))
    if not observations:
        raise DataValidationError("EIA validation failed: response contains no observations.")

    _ensure_unique(observations)
    return sorted(observations, key=lambda observation: observation.observation_date)


def _parse_date(value: object, prefix: str) -> date:
    if not isinstance(value, str):
        raise DataValidationError(f"{prefix}: period must be an ISO date string.")
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise DataValidationError(f"{prefix}: invalid period {value!r}.") from error


def _parse_price(value: object, prefix: str) -> Decimal:
    if value is None or isinstance(value, bool):
        raise DataValidationError(f"{prefix}: price value is missing or invalid.")
    try:
        price = Decimal(str(value))
    except (InvalidOperation, ValueError) as error:
        raise DataValidationError(f"{prefix}: price {value!r} is not numeric.") from error

    if not price.is_finite() or not isfinite(float(price)) or price <= 0:
        raise DataValidationError(f"{prefix}: price must be finite and strictly positive.")
    return price.quantize(Decimal("0.000001"))


def _ensure_unique(observations: Iterable[MarketPriceObservation]) -> None:
    seen: set[tuple[str, date, str]] = set()
    duplicates: list[str] = []
    for observation in observations:
        key = (observation.benchmark, observation.observation_date, observation.source)
        if key in seen:
            duplicates.append(observation.observation_date.isoformat())
        seen.add(key)
    if duplicates:
        duplicate_dates = ", ".join(sorted(duplicates))
        raise DataValidationError(
            "EIA validation failed: duplicate HENRY_HUB observations for "
            f"{duplicate_dates}."
        )
