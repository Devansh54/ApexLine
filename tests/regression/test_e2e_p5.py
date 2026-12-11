"""Phase P5 end-to-end system integration and regression test suite."""

from __future__ import annotations

from pathlib import Path
import platform
import time
import uuid

import pytest
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from streamlit.testing.v1 import AppTest

from src.analytics.query_runner import apply_views
from src.config import Settings
from src.database.connection import apply_schema, create_db_engine
from src.ingestion.storage import RawSnapshotStore
from src.transformation.pipeline import transform_raw_season
from src.validation.checks import validate_transformed_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPECTED_PERF_COUNTS = {
    "v_gp_race_sessions": 24,
    "v_race_results_analytics": 479,
    "v_pit_stops_analytics": 821,
}


def _require_populated_season_for_perf(settings: Settings) -> tuple[str, dict[str, int]]:
    """Fail explicitly if PostgreSQL is unreachable or missing the loaded 2025 season (DEF-005)."""
    engine = create_db_engine(settings)
    try:
        with engine.connect() as conn:
            server_version = str(conn.execute(text("SHOW server_version")).scalar_one())
            counts = {
                view_name: int(conn.execute(text(f"SELECT COUNT(*) FROM {view_name}")).scalar_one())
                for view_name in EXPECTED_PERF_COUNTS
            }
    except SQLAlchemyError as exc:
        raise AssertionError(
            "PostgreSQL database is unavailable or uninitialized for populated performance verification "
            f"(target_db={settings.db_name} host={settings.db_host}:{settings.db_port}). "
            "Start PostgreSQL and run `python -m src.database.pipeline` first."
        ) from exc
    finally:
        engine.dispose()

    mismatches = [
        f"{name}={counts[name]} (expected {expected})"
        for name, expected in EXPECTED_PERF_COUNTS.items()
        if counts[name] != expected
    ]
    if mismatches:
        raise AssertionError(
            "Populated 2025 season dataset is required for performance testing; empty or incomplete DB rejected: "
            + ", ".join(mismatches)
        )
    return server_version, counts


def test_p5_full_pipeline_to_ui_reconciliation() -> None:
    """Verify raw snapshots -> ETL -> PostgreSQL -> SQL views -> Streamlit UI consistency."""
    settings = Settings.from_env()
    store = RawSnapshotStore(settings.raw_data_dir, year=settings.target_year)
    reconciliation = store.read_json(store.reconciliation_path())

    # 1. Raw -> Transform -> Validation
    transform_result = transform_raw_season(store, target_year=settings.target_year)
    validation = validate_transformed_dataset(transform_result, reconciliation_report=reconciliation)
    assert validation["status"] == "passed"

    # 2. PostgreSQL ground truth
    engine = create_db_engine(settings)
    try:
        with engine.connect() as conn:
            db_races = conn.execute(text("SELECT COUNT(*) FROM v_gp_race_sessions")).scalar_one()
            db_winners = conn.execute(
                text("SELECT COUNT(DISTINCT driver_number) FROM v_race_results_analytics WHERE position = 1 AND NOT dsq")
            ).scalar_one()
            db_pits = conn.execute(text("SELECT COUNT(*) FROM v_pit_stops_analytics")).scalar_one()
            db_fastest = conn.execute(
                text(
                    "SELECT MIN(stop_duration_seconds) FROM v_pit_stops_analytics "
                    "WHERE stop_duration_seconds IS NOT NULL AND stop_duration_seconds > 0"
                )
            ).scalar_one()
    finally:
        engine.dispose()

    assert db_races == transform_result.row_counts()["race_weather_summary"] == 24
    assert db_pits == transform_result.row_counts()["pit_stops"] == 821

    # 3. Streamlit UI matches PostgreSQL ground truth
    season = AppTest.from_file(str(PROJECT_ROOT / "app" / "pages" / "season_dashboard.py")).run(timeout=30)
    assert not season.exception
    metrics = {m.label: m.value for m in season.metric}
    assert metrics["Grand Prix Races"] == str(db_races)
    assert metrics["Unique Winners"] == str(db_winners)
    assert metrics["Total Pit-Lane Records"] == str(db_pits)
    assert metrics["Fastest Box Stop"] == f"{float(db_fastest):.3f} s"


def test_p5_all_pages_cold_and_warm_cache_performance() -> None:
    """Verify cold render, warm cached render, and populated 2025 timings across all 5 pages."""
    settings = Settings.from_env()
    server_version, counts = _require_populated_season_for_perf(settings)
    pages = [
        "app/pages/season_dashboard.py",
        "app/pages/race_explorer.py",
        "app/pages/driver_profile.py",
        "app/pages/team_comparison.py",
        "app/pages/pit_wall.py",
    ]
    print(
        f"\n[P5 PERF ENV] os={platform.system()} {platform.release()} | "
        f"python={platform.python_version()} | streamlit={st.__version__} | "
        f"pg={settings.db_host}:{settings.db_port}/{settings.db_name} ({server_version.split()[0]}) | "
        f"counts={counts}"
    )
    for rel_path in pages:
        st.cache_data.clear()
        st.cache_resource.clear()
        at_cold = AppTest.from_file(str(PROJECT_ROOT / rel_path))
        t0 = time.perf_counter()
        at_cold.run(timeout=30)
        cold_s = time.perf_counter() - t0
        assert not at_cold.exception
        assert not at_cold.error
        assert cold_s < 10.0

        if rel_path.endswith("season_dashboard.py"):
            metrics = {m.label: m.value for m in at_cold.metric}
            assert metrics["Grand Prix Races"] == "24"
            assert metrics["Total Pit-Lane Records"] == "821"
        elif rel_path.endswith("pit_wall.py"):
            metrics = {m.label: m.value for m in at_cold.metric}
            assert metrics["Filtered Pit-Lane Records"] == "821"

        at_warm = AppTest.from_file(str(PROJECT_ROOT / rel_path))
        t1 = time.perf_counter()
        at_warm.run(timeout=30)
        warm_s = time.perf_counter() - t1
        assert not at_warm.exception
        assert not at_warm.error
        assert warm_s < 3.0
        print(f"[P5 PERF PAGE] {rel_path}: cold={cold_s * 1000:.1f} ms | warm={warm_s * 1000:.1f} ms")


def test_def005_performance_guard_rejects_empty_and_unavailable_db(monkeypatch: pytest.MonkeyPatch) -> None:
    """DEF-005 regression: populated performance check must fail on empty or unreachable DBs."""
    # 1. Unavailable database must fail explicitly
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:SecretPass123@127.0.0.1:1/none?connect_timeout=1")
    with pytest.raises(AssertionError, match="unavailable or uninitialized") as err_info:
        _require_populated_season_for_perf(Settings.from_env())
    assert "SecretPass123" not in str(err_info.value)

    # 2. Empty database with schema + views but 0 rows must fail explicitly
    monkeypatch.delenv("DATABASE_URL", raising=False)
    base_settings = Settings.from_env()
    base_url = make_url(str(base_settings.sqlalchemy_database_url()))
    temp_db = f"apexline_def005_{uuid.uuid4().hex[:8]}"
    admin = create_engine(base_url, isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conn:
            conn.execute(text(f"CREATE DATABASE {temp_db} ENCODING 'UTF8' TEMPLATE template0"))
        temp_url = base_url.set(database=temp_db)
        temp_engine = create_engine(temp_url)
        try:
            apply_schema(temp_engine)
            apply_views(temp_engine)
        finally:
            temp_engine.dispose()

        monkeypatch.setenv("DATABASE_URL", temp_url.render_as_string(hide_password=False))
        with pytest.raises(AssertionError, match="empty or incomplete DB rejected"):
            _require_populated_season_for_perf(Settings.from_env())
    finally:
        with admin.connect() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS {temp_db} WITH (FORCE)"))
        admin.dispose()
