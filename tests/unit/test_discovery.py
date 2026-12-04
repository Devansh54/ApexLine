"""Unit tests for meeting/session discovery and UTC parsing (UT-02, UT-04)."""

from __future__ import annotations

from datetime import timezone
import pytest

from src.ingestion.client import PayloadValidationError
from src.ingestion.discovery import build_session_manifest, parse_utc_timestamp
from tests.fixtures.openf1_samples import SAMPLE_MEETINGS, SAMPLE_SESSIONS


def test_ut02_parse_utc_timestamp_variants() -> None:
    dt_z = parse_utc_timestamp("2025-03-16T04:00:00Z")
    assert dt_z.tzinfo == timezone.utc
    assert dt_z.hour == 4

    dt_offset = parse_utc_timestamp("2025-03-16T09:30:00+05:30")
    assert dt_offset.tzinfo == timezone.utc
    assert dt_offset.hour == 4
    assert dt_offset.minute == 0

    with pytest.raises(ValueError):
        parse_utc_timestamp("not-a-date")
    with pytest.raises(ValueError):
        parse_utc_timestamp("")


def test_ut04_manifest_selects_only_non_testing_non_cancelled_gp_races() -> None:
    manifest = build_session_manifest(SAMPLE_MEETINGS, SAMPLE_SESSIONS, target_year=2025)

    summary = manifest["summary"]
    assert summary["total_meetings"] == 4
    assert summary["testing_meetings"] == 1
    assert summary["cancelled_meetings"] == 1
    assert summary["sprint_sessions"] == 1
    assert summary["eligible_race_sessions"] == 2

    eligible_keys = [r["session_key"] for r in manifest["eligible_race_sessions"]]
    assert eligible_keys == [9693, 9998]

    reasons = {s["session_key"]: s["exclusion_reason"] for s in manifest["excluded_sessions"]}
    assert reasons[9680] == "testing_meeting"
    assert reasons[9690] == "non_gp_race_session:Qualifying/Qualifying"
    assert reasons[9993] == "non_gp_race_session:Sprint/Race"
    assert reasons[99991] == "cancelled_meeting"
    assert reasons[99992] == "cancelled_session"


def test_ut04_rejects_missing_required_keys() -> None:
    bad_meetings = [{"meeting_key": 1, "meeting_name": "Test"}]  # missing date_start, year
    with pytest.raises(PayloadValidationError, match="Missing required keys"):
        build_session_manifest(bad_meetings, [], target_year=2025)
