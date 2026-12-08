"""PostgreSQL integration tests for P2 schema, loading, FKs, and idempotency (UT-10, IT-01..IT-04)."""

from __future__ import annotations

from dataclasses import replace

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

from src.analytics.contracts import get_season_summary, get_season_winners
from src.config import Settings
from src.database.connection import apply_schema, check_connection, create_db_engine
from src.database.loader import fetch_table_counts, load_transformed_dataset
from src.database.pipeline import EXPECTED_SQL_VIEWS, run_p2_pipeline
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


def test_def001_fresh_database_pipeline_creates_tables_and_views_idempotently(tmp_path) -> None:
    settings = Settings.from_env()
    base_url = settings.sqlalchemy_database_url()
    if isinstance(base_url, str):
        postgres_url = base_url.rsplit("/", 1)[0] + "/postgres"
        fresh_url = base_url.rsplit("/", 1)[0] + "/apexline_test_fresh_p5"
    else:
        postgres_url = base_url.set(database="postgres")
        fresh_url = base_url.set(database="apexline_test_fresh_p5")

    admin_engine = create_engine(postgres_url, isolation_level="AUTOCOMMIT")
    with admin_engine.connect() as conn:
        conn.execute(text("DROP DATABASE IF EXISTS apexline_test_fresh_p5 WITH (FORCE)"))
        conn.execute(text("CREATE DATABASE apexline_test_fresh_p5"))

    fresh_settings = replace(
        settings,
        database_url=str(fresh_url) if isinstance(base_url, str) else fresh_url.render_as_string(hide_password=False),
        processed_data_dir=tmp_path / "processed",
    )

    try:
        # First execution on completely empty database
        first_report = run_p2_pipeline(fresh_settings)
        assert set(first_report["views_verified"]) == EXPECTED_SQL_VIEWS

        # Second execution must remain idempotent without duplicate rows or broken views
        second_report = run_p2_pipeline(fresh_settings)
        assert second_report["database_table_counts"]["race_results"] == 479
        assert second_report["database_table_counts"]["pit_stops"] == 821
        assert second_report["database_table_counts"]["tyre_stints"] == 1318

        fresh_engine = create_db_engine(fresh_settings)
        try:
            existing_views = set(inspect(fresh_engine).get_view_names())
            assert EXPECTED_SQL_VIEWS.issubset(existing_views)
            summary = get_season_summary(2025, engine=fresh_engine)
            winners = get_season_winners(2025, engine=fresh_engine)
            assert int(summary.iloc[0]["total_races"]) == 24
            assert len(winners) == 24
        finally:
            fresh_engine.dispose()
    finally:
        with admin_engine.connect() as conn:
            conn.execute(text("DROP DATABASE IF EXISTS apexline_test_fresh_p5 WITH (FORCE)"))
        admin_engine.dispose()
