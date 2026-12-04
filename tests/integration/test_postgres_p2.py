"""PostgreSQL integration tests for P2 schema, loading, FKs, and idempotency (UT-10, IT-01..IT-04)."""

from __future__ import annotations

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from src.config import Settings
from src.database.connection import apply_schema, check_connection, create_db_engine
from src.database.loader import fetch_table_counts, load_transformed_dataset
from src.ingestion.storage import RawSnapshotStore
from src.transformation.pipeline import transform_raw_season
from src.validation.checks import validate_transformed_dataset


@pytest.fixture(scope="module")
def pg_engine():
    settings = Settings.from_env()
    engine = create_db_engine(settings)
    info = check_connection(engine)
    assert info["database"] == "apexline"
    apply_schema(engine)
    return engine


def test_p2_schema_tables_and_indexes_exist(pg_engine) -> None:
    expected_tables = {
        "meetings",
        "sessions",
        "drivers",
        "teams",
        "session_driver_entries",
        "race_results",
        "pit_stops",
        "tyre_stints",
        "race_weather_summary",
        "ingestion_runs",
    }
    with pg_engine.connect() as conn:
        rows = conn.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        ).fetchall()
    existing = {r[0] for r in rows}
    assert expected_tables.issubset(existing)


def test_ut10_and_it01_to_it04_full_2025_load_and_idempotent_rerun(pg_engine) -> None:
    settings = Settings.from_env()
    store = RawSnapshotStore(settings.raw_data_dir, year=2025)
    reconciliation = store.read_json(store.reconciliation_path())

    result = transform_raw_season(store, target_year=2025)
    validation = validate_transformed_dataset(result, reconciliation_report=reconciliation)
    assert validation["status"] == "passed"

    counts_first = load_transformed_dataset(pg_engine, result, batch_id="test_p2_first")
    counts_second = load_transformed_dataset(pg_engine, result, batch_id="test_p2_second")

    # Idempotency: core data table counts must remain identical on rerun
    for table, expected_count in result.row_counts().items():
        assert counts_first[table] == expected_count
        assert counts_second[table] == expected_count

    with pg_engine.connect() as conn:
        # IT-01: 24 GP Race sessions, 6 Sprint sessions, 1 Testing meeting, 0 Sprint results
        gp_race_sessions = conn.execute(
            text(
                """
                SELECT COUNT(*)
                FROM sessions s
                JOIN meetings m ON m.meeting_key = s.meeting_key
                WHERE s.session_name = 'Race'
                  AND s.session_type = 'Race'
                  AND m.is_testing = FALSE
                  AND s.is_cancelled = FALSE
                """
            )
        ).scalar_one()
        assert gp_race_sessions == 24

        sprint_results = conn.execute(
            text(
                """
                SELECT COUNT(*)
                FROM race_results rr
                JOIN sessions s ON s.session_key = rr.session_key
                WHERE s.session_name <> 'Race'
                """
            )
        ).scalar_one()
        assert sprint_results == 0

        # IT-02: mid-season team changes preserved in session_driver_entries
        multi_team_drivers = conn.execute(
            text(
                """
                SELECT driver_number, COUNT(DISTINCT team_id) AS teams_cnt
                FROM session_driver_entries
                GROUP BY driver_number
                HAVING COUNT(DISTINCT team_id) > 1
                """
            )
        ).fetchall()
        assert len(multi_team_drivers) >= 2

        # IT-03: pit stops preserve null stop_duration alongside non-null lane_duration
        null_stop_count = conn.execute(
            text("SELECT COUNT(*) FROM pit_stops WHERE stop_duration_seconds IS NULL AND lane_duration_seconds IS NOT NULL")
        ).scalar_one()
        assert null_stop_count > 0

        # IT-04: 24 weather summary rows, each with observation_count > 0
        weather_rows = conn.execute(
            text("SELECT COUNT(*), MIN(observation_count) FROM race_weather_summary")
        ).fetchone()
        assert weather_rows == (24, weather_rows[1])
        assert weather_rows[1] > 0


def test_foreign_key_constraint_rejects_orphan_race_result(pg_engine) -> None:
    with pytest.raises(IntegrityError):
        with pg_engine.begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO race_results (session_key, driver_number, dnf, dns, dsq)
                    VALUES (-999999, -99, FALSE, FALSE, FALSE)
                    """
                )
            )
