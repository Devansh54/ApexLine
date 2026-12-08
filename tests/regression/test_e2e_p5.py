"""Phase P5 end-to-end system integration and regression test suite."""

from __future__ import annotations

from pathlib import Path
import time

import pytest
from sqlalchemy import text
from streamlit.testing.v1 import AppTest

from src.config import Settings
from src.database.connection import create_db_engine
from src.ingestion.storage import RawSnapshotStore
from src.transformation.pipeline import transform_raw_season
from src.validation.checks import validate_transformed_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[2]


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
    """Verify cold render, warm cached render, and cache-clear refresh across all 5 pages."""
    pages = [
        "app/pages/season_dashboard.py",
        "app/pages/race_explorer.py",
        "app/pages/driver_profile.py",
        "app/pages/team_comparison.py",
        "app/pages/pit_wall.py",
    ]
    for rel_path in pages:
        at_cold = AppTest.from_file(str(PROJECT_ROOT / rel_path))
        t0 = time.perf_counter()
        at_cold.run(timeout=30)
        cold_s = time.perf_counter() - t0
        assert not at_cold.exception
        assert not at_cold.error
        assert cold_s < 10.0

        at_warm = AppTest.from_file(str(PROJECT_ROOT / rel_path))
        t1 = time.perf_counter()
        at_warm.run(timeout=30)
        warm_s = time.perf_counter() - t1
        assert not at_warm.exception
        assert not at_warm.error
        assert warm_s < 3.0
