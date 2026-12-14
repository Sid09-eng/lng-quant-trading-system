"""Runtime configuration loaded from the environment.

Source definitions that are safe to version live in ``config/data_sources.yaml``.
Secrets remain in the environment only.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml


class ConfigurationError(ValueError):
    """Raised when a required runtime setting is absent or invalid."""


@dataclass(frozen=True)
class EIASettings:
    """Settings required to retrieve the Week 1 EIA series."""

    api_key: str
    data_dir: Path = Path("data")
    api_base_url: str = "https://api.eia.gov/v2"
    route: str = "natural-gas/pri/fut/data/"
    series_id: str = "RNGWHHD"
    accepted_source_units: frozenset[str] = frozenset(
        {"Dollars per Million Btu", "$/MMBtu", "USD/MMBtu"}
    )


def load_eia_settings(
    environ: dict[str, str] | None = None, source_config_path: Path | None = None
) -> EIASettings:
    """Load EIA credentials from the environment and source contract from YAML."""
    environment = os.environ if environ is None else environ
    api_key = environment.get("EIA_API_KEY", "").strip()
    if not api_key:
        raise ConfigurationError("EIA_API_KEY must be set before requesting EIA data.")

    configured_data_dir = environment.get("LNG_QUANT_DATA_DIR", "data").strip()
    if not configured_data_dir:
        raise ConfigurationError("LNG_QUANT_DATA_DIR cannot be empty.")

    source_config = _load_eia_source_config(source_config_path)
    return EIASettings(
        api_key=api_key,
        data_dir=Path(configured_data_dir),
        api_base_url=_required_text(source_config, "api_base_url"),
        route=_required_text(source_config, "route"),
        series_id=_required_text(source_config, "series_id"),
        accepted_source_units=frozenset(_required_string_list(source_config, "accepted_source_units")),
    )


def _load_eia_source_config(source_config_path: Path | None) -> dict[str, object]:
    path = source_config_path or Path(__file__).resolve().parents[2] / "config" / "data_sources.yaml"
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise ConfigurationError(f"Unable to read source configuration: {path}") from error
    if not isinstance(document, dict) or not isinstance(document.get("eia_henry_hub"), dict):
        raise ConfigurationError("Source configuration must define eia_henry_hub.")
    return document["eia_henry_hub"]


def _required_text(config: dict[str, object], key: str) -> str:
    value = config.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ConfigurationError(f"Source configuration requires non-empty {key!r}.")
    return value.strip()


def _required_string_list(config: dict[str, object], key: str) -> list[str]:
    value = config.get(key)
    if not isinstance(value, list) or not value or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ConfigurationError(f"Source configuration requires a non-empty string list for {key!r}.")
    return [item.strip() for item in value]
