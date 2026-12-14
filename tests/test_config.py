from pathlib import Path

import pytest

from lng_quant.config import ConfigurationError, load_eia_settings


def test_loads_eia_settings_from_environment() -> None:
    settings = load_eia_settings({"EIA_API_KEY": "test-key", "LNG_QUANT_DATA_DIR": "custom-data"})

    assert settings.api_key == "test-key"
    assert settings.data_dir == Path("custom-data")
    assert settings.series_id == "RNGWHHD"
    assert "Dollars per Million Btu" in settings.accepted_source_units


def test_rejects_missing_source_configuration(tmp_path: Path) -> None:
    missing_path = tmp_path / "missing.yaml"

    with pytest.raises(ConfigurationError, match="Unable to read"):
        load_eia_settings({"EIA_API_KEY": "test-key"}, source_config_path=missing_path)


def test_requires_eia_api_key() -> None:
    with pytest.raises(ConfigurationError, match="EIA_API_KEY"):
        load_eia_settings({})


def test_rejects_empty_data_directory() -> None:
    with pytest.raises(ConfigurationError, match="DATA_DIR"):
        load_eia_settings({"EIA_API_KEY": "test-key", "LNG_QUANT_DATA_DIR": ""})
