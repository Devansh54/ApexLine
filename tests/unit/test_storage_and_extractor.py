"""Unit tests for raw snapshot persistence, idempotency, and P1 extraction reconciliation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from src.config import Settings
from src.ingestion.client import EndpointResponse, OpenF1ClientError
from src.ingestion.extractor import main as extractor_main, run_p1_extraction
from src.ingestion.storage import RawSnapshotStore
from tests.fixtures.openf1_samples import (
    SAMPLE_DRIVERS,
    SAMPLE_MEETINGS,
    SAMPLE_PIT,
    SAMPLE_RESULTS,
    SAMPLE_SESSIONS,
    SAMPLE_STINTS,
    SAMPLE_WEATHER,
)


class _StubOpenF1Client:
    def __init__(self, fail_endpoints: set[tuple[str, int | None]] | None = None) -> None:
        self.fail_endpoints = fail_endpoints or set()
        self.call_history: list[tuple[str, dict[str, Any]]] = []

    def get(self, endpoint: str, **params: Any) -> EndpointResponse:
        self.call_history.append((endpoint, dict(params)))
        sk = params.get("session_key")
        if (endpoint, sk) in self.fail_endpoints:
            raise OpenF1ClientError(
                f"Simulated failure on {endpoint} {sk}",
                endpoint=endpoint,
                status_code=503,
                attempts=3,
            )

        payload_map: dict[str, list[dict[str, Any]]] = {
            "meetings": SAMPLE_MEETINGS,
            "sessions": SAMPLE_SESSIONS,
            "drivers": SAMPLE_DRIVERS,
            "session_result": SAMPLE_RESULTS,
            "pit": SAMPLE_PIT,
            "stints": SAMPLE_STINTS,
            "weather": SAMPLE_WEATHER,
        }
        return EndpointResponse(
            endpoint=endpoint,
            params=dict(params),
            data=payload_map[endpoint],
            status_code=200,
            elapsed_ms=12.5,
            attempts=1,
            fetched_at_utc="2026-12-04T00:00:00+00:00",
        )


def _test_settings(tmp_path: Path) -> Settings:
    return Settings(
        openf1_base_url="https://api.openf1.org/v1",
        target_year=2025,
        request_delay_seconds=0.0,
        request_timeout_seconds=5.0,
        max_retries=0,
        backoff_base_seconds=0.0,
        raw_data_dir=tmp_path / "raw",
        processed_data_dir=tmp_path / "processed",
        log_level="INFO",
    )


def test_p1_extraction_persists_snapshots_and_reuses_cache_on_rerun(tmp_path: Path) -> None:
    settings = _test_settings(tmp_path)
    client = _StubOpenF1Client()

    first_report = run_p1_extraction(settings, client=client)  # type: ignore[arg-type]
    assert first_report["overall_status"] == "complete"
    assert first_report["expected_race_sessions"] == 2
    assert first_report["expected_endpoint_calls"] == 10
    assert first_report["succeeded_count"] == 10
    assert first_report["api_fetched_count"] == 10
    assert first_report["cached_reused_count"] == 0
    assert first_report["failed_count"] == 0
    # 2 catalogue calls + 10 race endpoint calls
    assert len(client.call_history) == 12

    store = RawSnapshotStore(settings.raw_data_dir, year=2025)
    assert store.manifest_path().exists()
    assert store.reconciliation_path().exists()
    assert store.session_endpoint_path(9693, "drivers").exists()
    assert store.session_endpoint_path(9998, "weather").exists()

    # Rerun without force_refresh must reuse all local snapshots without calling API
    second_client = _StubOpenF1Client()
    second_report = run_p1_extraction(settings, client=second_client)  # type: ignore[arg-type]
    assert second_report["overall_status"] == "complete"
    assert second_report["api_fetched_count"] == 0
    assert second_report["cached_reused_count"] == 10
    assert second_client.call_history == []


def test_p1_extraction_reports_partial_failure_and_retries_only_failed_endpoint(tmp_path: Path) -> None:
    settings = _test_settings(tmp_path)
    failing_client = _StubOpenF1Client(fail_endpoints={("weather", 9998)})

    partial_report = run_p1_extraction(settings, client=failing_client)  # type: ignore[arg-type]
    assert partial_report["overall_status"] == "partial"
    assert partial_report["succeeded_count"] == 9
    assert partial_report["failed_count"] == 1
    assert partial_report["failures"][0]["session_key"] == 9998
    assert partial_report["failures"][0]["endpoint"] == "weather"

    # Retry with healthy client: only the 1 missing endpoint should call the API
    recovery_client = _StubOpenF1Client()
    recovered_report = run_p1_extraction(settings, client=recovery_client)  # type: ignore[arg-type]
    assert recovered_report["overall_status"] == "complete"
    assert recovered_report["cached_reused_count"] == 9
    assert recovered_report["api_fetched_count"] == 1
    assert recovery_client.call_history == [("weather", {"session_key": 9998})]


def test_corrupt_snapshot_is_ignored_and_cli_exits_nonzero_on_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = RawSnapshotStore(tmp_path / "raw", year=2025)
    bad_file = store.session_endpoint_path(9693, "pit")
    bad_file.parent.mkdir(parents=True, exist_ok=True)
    bad_file.write_text("{corrupt", encoding="utf-8")
    assert not store.has_valid_list_snapshot(bad_file)

    monkeypatch.setenv("RAW_DATA_DIR", str(tmp_path / "raw"))
    monkeypatch.setenv("OPENF1_MAX_RETRIES", "0")
    monkeypatch.setenv("OPENF1_BASE_URL", "http://127.0.0.1:9")  # unreachable
    monkeypatch.setenv("REQUEST_TIMEOUT_SECONDS", "0.2")

    # Verify CLI raises/handles unreachable endpoint cleanly on catalogue or fails visibly
    with pytest.raises(OpenF1ClientError):
        extractor_main([])
