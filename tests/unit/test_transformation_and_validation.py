"""Unit tests for P2 normalization, transformation, and validation (UT-03, UT-05..UT-09)."""

from __future__ import annotations

from pathlib import Path
import pytest
from sqlalchemy.engine import make_url

from src.config import Settings
from src.transformation.normalizers import (
    compute_stint_length,
    normalize_hex_colour,
    parse_gap_to_leader,
    to_bool,
    to_optional_float,
    to_optional_int,
)
from src.transformation.pipeline import (
    TransformResult,
    transform_drivers_and_entries,
    transform_meetings,
    transform_pit_stops,
    transform_race_results,
    transform_sessions,
    transform_tyre_stints,
    transform_weather_summaries,
)
from src.validation.checks import DataValidationError, validate_transformed_dataset
from tests.fixtures.openf1_samples import SAMPLE_MEETINGS, SAMPLE_SESSIONS


def test_sqlalchemy_url_handles_special_password_characters(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("DB_HOST", raising=False)
    monkeypatch.delenv("DB_PORT", raising=False)
    monkeypatch.setenv("DB_USER", "apexline_user")
    monkeypatch.setenv("DB_PASSWORD", "p@ss:w/rd#123?!")
    settings = Settings.from_env(env_file=tmp_path / "missing.env", project_root=tmp_path)
    url = settings.sqlalchemy_database_url()
    assert str(url.password) == "p@ss:w/rd#123?!"
    assert url.host == "127.0.0.1"
    assert url.port == 5433


def test_def012_settings_env_isolation_across_dotenv_and_process_env(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    for var in ("DATABASE_URL", "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"):
        monkeypatch.delenv(var, raising=False)

    # 1. Missing .env uses default host 127.0.0.1 and port 5433
    monkeypatch.setenv("DB_USER", "apexline_user")
    monkeypatch.setenv("DB_PASSWORD", "p@ss:w/rd#123?!")
    missing_env = Settings.from_env(env_file=tmp_path / "missing.env", project_root=tmp_path).sqlalchemy_database_url()
    assert missing_env.host == "127.0.0.1"
    assert missing_env.port == 5433

    # 2. Existing .env overrides defaults when process vars absent
    for var in ("DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD"):
        monkeypatch.delenv(var, raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DB_HOST=127.0.0.1\nDB_PORT=5543\nDB_NAME=apexline\nDB_USER=apexline_user\nDB_PASSWORD=p@ss:w/rd#123?!\n",
        encoding="utf-8",
    )
    from_dotenv = Settings.from_env(env_file=env_file, project_root=tmp_path).sqlalchemy_database_url()
    assert from_dotenv.port == 5543
    assert str(from_dotenv.password) == "p@ss:w/rd#123?!"

    # 3. Explicit process env overrides .env cleanly
    monkeypatch.setenv("DB_PORT", "5499")
    monkeypatch.setenv("DB_HOST", "127.0.0.2")
    from_proc = Settings.from_env(env_file=env_file, project_root=tmp_path).sqlalchemy_database_url()
    assert from_proc.host == "127.0.0.2"
    assert from_proc.port == 5499

    # 4. Explicit DATABASE_URL takes precedence over DB_* fields
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://ro_user:SafePass99@db.local:5555/apexline")
    from_dsn = make_url(str(Settings.from_env(env_file=env_file, project_root=tmp_path).sqlalchemy_database_url()))
    assert from_dsn.host == "db.local"
    assert from_dsn.port == 5555
    assert str(from_dsn.password) == "SafePass99"


def test_ut03_null_preservation_never_coerces_to_zero() -> None:
    assert to_optional_int(None) is None
    assert to_optional_int(float("nan")) is None
    assert to_optional_int("") is None
    assert to_optional_int(0) == 0

    assert to_optional_float(None) is None
    assert to_optional_float("") is None
    assert to_optional_float(0.0) == 0.0

    assert normalize_hex_colour("#ff8000") == "FF8000"
    assert normalize_hex_colour("invalid") is None
    assert to_bool(1) is True
    assert to_bool(0) is False


def test_ut05_session_specific_team_mapping_for_driver_team_change() -> None:
    raw_drivers = {
        9693: [
            {
                "session_key": 9693,
                "driver_number": 30,
                "full_name": "Liam LAWSON",
                "first_name": "Liam",
                "last_name": "Lawson",
                "name_acronym": "LAW",
                "team_name": "Red Bull Racing",
                "team_colour": "3671C6",
            }
        ],
        9998: [
            {
                "session_key": 9998,
                "driver_number": 30,
                "full_name": "Liam LAWSON",
                "first_name": "Liam",
                "last_name": "Lawson",
                "name_acronym": "LAW",
                "team_name": "Racing Bulls",
                "team_colour": "6692FF",
            }
        ],
    }
    drivers_df, teams_df, entries_df = transform_drivers_and_entries(
        raw_drivers, valid_race_session_keys={9693, 9998}
    )

    assert len(drivers_df) == 1
    assert set(teams_df["team_name"]) == {"Red Bull Racing", "Racing Bulls"}
    by_session = dict(zip(entries_df["session_key"], entries_df["team_name"]))
    assert by_session == {9693: "Red Bull Racing", 9998: "Racing Bulls"}


def test_ut06_stint_length_and_invalid_bounds_flagging() -> None:
    assert compute_stint_length(1, 20) == (20, True)
    assert compute_stint_length(1, None) == (None, False)
    assert compute_stint_length(3, 1) == (None, False)

    anomalies: list[dict] = []
    stints_df = transform_tyre_stints(
        {
            9693: [
                {
                    "session_key": 9693,
                    "driver_number": 30,
                    "stint_number": 3,
                    "compound": "INTERMEDIATE",
                    "lap_start": 3,
                    "lap_end": 1,
                    "tyre_age_at_start": 0,
                }
            ]
        },
        valid_entry_keys={(9693, 30)},
        anomalies=anomalies,
    )
    assert len(stints_df) == 1
    assert bool(stints_df.iloc[0]["is_valid_lap_range"]) is False
    assert any(a["type"] == "invalid_or_null_lap_range" for a in anomalies)


def test_ut07_weather_summary_rainfall_and_missing_observations() -> None:
    anomalies: list[dict] = []
    weather_df = transform_weather_summaries(
        {
            9693: [
                {"date": "2025-03-16T04:00:00+00:00", "air_temperature": 16.0, "track_temperature": 20.0, "humidity": 90.0, "rainfall": 0},
                {"date": "2025-03-16T04:01:00+00:00", "air_temperature": 18.0, "track_temperature": 22.0, "humidity": 92.0, "rainfall": 1},
            ],
            9998: [],
        },
        valid_race_session_keys={9693, 9998},
        anomalies=anomalies,
    )
    assert len(weather_df) == 1
    row = weather_df.iloc[0]
    assert row["avg_air_temp"] == 17.0
    assert row["avg_track_temp"] == 21.0
    assert row["max_track_temp"] == 22.0
    assert row["avg_humidity"] == 91.0
    assert bool(row["had_rain"]) is True
    assert row["observation_count"] == 2
    assert any(a["type"] == "no_observations" and a["session_key"] == 9998 for a in anomalies)


def test_ut08_pit_lane_vs_stationary_stop_duration() -> None:
    pits_df = transform_pit_stops(
        {
            9693: [
                {
                    "session_key": 9693,
                    "driver_number": 4,
                    "lap_number": 2,
                    "date": "2025-03-16T04:23:12+00:00",
                    "lane_duration": 13.3,
                    "stop_duration": None,
                    "pit_duration": 13.3,
                },
                {
                    "session_key": 9693,
                    "driver_number": 4,
                    "lap_number": 44,
                    "date": "2025-03-16T05:15:10+00:00",
                    "lane_duration": 21.54,
                    "stop_duration": 2.41,
                    "pit_duration": 21.54,
                },
            ]
        },
        valid_entry_keys={(9693, 4)},
    )
    assert len(pits_df) == 2
    assert pits_df.iloc[0]["lane_duration_seconds"] == 13.3
    assert pits_df.iloc[0]["stop_duration_seconds"] is None or str(pits_df.iloc[0]["stop_duration_seconds"]) == "nan"
    assert pits_df.iloc[1]["stop_duration_seconds"] == 2.41


def test_ut09_gap_parser_and_results_points() -> None:
    assert parse_gap_to_leader(0) == ("0", 0.0)
    assert parse_gap_to_leader(4.512) == ("4.512", 4.512)
    assert parse_gap_to_leader("+1 LAP") == ("+1 LAP", None)
    assert parse_gap_to_leader(None) == (None, None)

    results_df = transform_race_results(
        {
            9693: [
                {
                    "session_key": 9693,
                    "driver_number": 4,
                    "position": 1,
                    "number_of_laps": 57,
                    "points": 25.0,
                    "duration": 6126.304,
                    "gap_to_leader": 0,
                    "dnf": False,
                    "dns": False,
                    "dsq": False,
                },
                {
                    "session_key": 9693,
                    "driver_number": 30,
                    "position": None,
                    "number_of_laps": 46,
                    "points": 0.0,
                    "duration": None,
                    "gap_to_leader": None,
                    "dnf": True,
                    "dns": False,
                    "dsq": False,
                },
            ]
        },
        valid_entry_keys={(9693, 4), (9693, 30)},
    )
    assert len(results_df) == 2
    assert results_df.iloc[0]["points"] == 25.0
    assert bool(results_df.iloc[1]["dnf"]) is True


def test_validation_blocks_sprint_session_in_race_results() -> None:
    meetings_df = transform_meetings(SAMPLE_MEETINGS, target_year=2025)
    sessions_df = transform_sessions(
        SAMPLE_SESSIONS,
        valid_meeting_keys=set(meetings_df["meeting_key"]),
        target_year=2025,
    )
    # 9993 is Sprint in SAMPLE_SESSIONS -> must be rejected if injected into race_results
    drivers_df, teams_df, entries_df = transform_drivers_and_entries(
        {
            9993: [
                {
                    "session_key": 9993,
                    "driver_number": 4,
                    "full_name": "Lando NORRIS",
                    "first_name": "Lando",
                    "last_name": "Norris",
                    "name_acronym": "NOR",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                }
            ]
        },
        valid_race_session_keys={9993},
    )
    results_df = transform_race_results(
        {
            9993: [
                {
                    "session_key": 9993,
                    "driver_number": 4,
                    "position": 1,
                    "number_of_laps": 19,
                    "points": 8.0,
                    "dnf": False,
                    "dns": False,
                    "dsq": False,
                }
            ]
        },
        valid_entry_keys={(9993, 4)},
    )
    bad_result = TransformResult(
        meetings=meetings_df,
        sessions=sessions_df,
        drivers=drivers_df,
        teams=teams_df,
        session_driver_entries=entries_df,
        race_results=results_df,
        pit_stops=transform_pit_stops({}, valid_entry_keys=set()),
        tyre_stints=transform_tyre_stints({}, valid_entry_keys=set()),
        race_weather_summary=transform_weather_summaries({}, valid_race_session_keys=set()),
    )
    with pytest.raises(DataValidationError, match="non-GP-Race session_keys"):
        validate_transformed_dataset(bad_result)
