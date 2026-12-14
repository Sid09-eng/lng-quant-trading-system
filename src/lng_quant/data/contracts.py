"""Typed contracts for source-normalised market observations."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

import pyarrow as pa


MARKET_PRICE_SCHEMA = pa.schema(
    [
        pa.field("benchmark", pa.string(), nullable=False),
        pa.field("observation_date", pa.date32(), nullable=False),
        pa.field("price", pa.decimal128(14, 6), nullable=False),
        pa.field("currency", pa.string(), nullable=False),
        pa.field("unit", pa.string(), nullable=False),
        pa.field("source", pa.string(), nullable=False),
        pa.field("source_series_id", pa.string(), nullable=False),
        pa.field("published_at", pa.timestamp("us", tz="UTC"), nullable=True),
        pa.field("retrieved_at", pa.timestamp("us", tz="UTC"), nullable=False),
    ]
)


@dataclass(frozen=True)
class MarketPriceObservation:
    """A validated daily market-price observation ready for Parquet."""

    benchmark: str
    observation_date: date
    price: Decimal
    currency: str
    unit: str
    source: str
    source_series_id: str
    published_at: datetime | None
    retrieved_at: datetime

    def to_record(self) -> dict[str, object]:
        return {
            "benchmark": self.benchmark,
            "observation_date": self.observation_date,
            "price": self.price,
            "currency": self.currency,
            "unit": self.unit,
            "source": self.source,
            "source_series_id": self.source_series_id,
            "published_at": self.published_at,
            "retrieved_at": self.retrieved_at,
        }
