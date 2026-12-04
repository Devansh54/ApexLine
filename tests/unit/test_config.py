"""Unit tests for configuration loading."""

from __future__ import annotations

from pathlib import Path
import pytest

from src.config import Settings


def test_settings_defaults_without_env_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for var in (
        "OPENF1_BASE_URL",
        "OPENF1_TARGET_YEAR",
        "REQUEST_DELAY_SECONDS",
        "REQUEST_TIMEOUT_SECONDS",
        "OPENF1_MAX_RETRIES",
        "OPENF1_BACKOFF_BASE_SECONDS",
        "RAW_DATA_DIR",
        "PROCESSED_DATA_DIR",
        "LOG_LEVEL",
        "DATABASE_URL",
    ):
        monkeypatch.delenv(var, raising=False)

    settings = Settings.from_env(env_file=tmp_path / "missing.env", project_root=tmp_path)
    assert settings.openf1_base_url == "https://api.openf1.org/v1"
    assert settings.target_year == 2025
    assert settings.request_delay_seconds == 2.1
    assert settings.raw_data_dir == tmp_path / "data" / "raw"
    assert settings.database_url is None


def test_settings_loads_custom_env_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for var in ("OPENF1_BASE_URL", "REQUEST_DELAY_SECONDS", "LOG_LEVEL"):
        monkeypatch.delenv(var, raising=False)

    env_file = tmp_path / ".env"
    env_file.write_text(
        "OPENF1_BASE_URL=https://example.org/v1/\nREQUEST_DELAY_SECONDS=0.5\nLOG_LEVEL=debug\n",
        encoding="utf-8",
    )
    settings = Settings.from_env(env_file=env_file, project_root=tmp_path)
    assert settings.openf1_base_url == "https://example.org/v1"
    assert settings.request_delay_seconds == 0.5
    assert settings.log_level == "DEBUG"


def test_settings_rejects_invalid_values(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OPENF1_TARGET_YEAR", "2020")
    with pytest.raises(ValueError, match="OPENF1_TARGET_YEAR"):
        Settings.from_env(env_file=tmp_path / "none.env", project_root=tmp_path)

    monkeypatch.setenv("OPENF1_TARGET_YEAR", "2025")
    monkeypatch.setenv("OPENF1_BASE_URL", "ftp://invalid")
    with pytest.raises(ValueError, match="OPENF1_BASE_URL"):
        Settings.from_env(env_file=tmp_path / "none.env", project_root=tmp_path)
