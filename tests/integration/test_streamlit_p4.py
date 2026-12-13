"""Live PostgreSQL 16 + Streamlit AppTest integration & E2E journey tests for P4."""

from __future__ import annotations

from pathlib import Path
import time

import pytest
from streamlit.testing.v1 import AppTest

from src.analytics.query_runner import apply_views
from src.config import Settings
from src.database.connection import create_db_engine


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module", autouse=True)
def ensure_views_ready() -> None:
    engine = create_db_engine(Settings.from_env())
    try:
        apply_views(engine)
    finally:
        engine.dispose()


def _run_app_file(rel_path: str) -> AppTest:
    return AppTest.from_file(str(PROJECT_ROOT / rel_path)).run(timeout=30)


def test_p4_entrypoint_connects_to_postgres() -> None:
    app = _run_app_file("app/main.py")
    assert not app.exception
    assert not app.error
    assert any("apexline" in s.value for s in app.sidebar.success)


def test_e2e_journey1_season_dashboard_and_race_explorer() -> None:
    # Season Dashboard KPIs match live 2025 PostgreSQL dataset
    season = _run_app_file("app/pages/season_dashboard.py")
    assert not season.exception
    assert not season.error
    metrics = {m.label: m.value for m in season.metric}
    assert metrics["Grand Prix Races"] == "24"
    assert metrics["Unique Winners"] == "4"
    assert metrics["Total Pit-Lane Records"] == "821"

    # Race Explorer: default Round 1 (Australian GP) includes invalid-stint warning & filters
    race = _run_app_file("app/pages/race_explorer.py")
    assert not race.exception
    assert not race.error
    assert any("invalid lap bounds" in w.value for w in race.warning)

    # Filter to McLaren via multiselect
    race.multiselect[0].select("McLaren").run(timeout=30)
    assert not race.exception
    assert not race.error


def test_e2e_journey2_driver_profile_handles_team_switch_and_driver_selection() -> None:
    driver = _run_app_file("app/pages/driver_profile.py")
    assert not driver.exception
    assert not driver.error

    # Select Liam Lawson (#30) who switched teams mid-season
    lawson_opt = next(opt for opt in driver.selectbox[0].options if "#30" in opt)
    driver.selectbox[0].select(lawson_opt).run(timeout=30)
    assert not driver.exception
    metrics = {m.label: m.value for m in driver.metric}
    assert metrics["Teams Raced For"] == "2"
    assert any("Mid-season team transfer" in info.value for info in driver.info)


def test_e2e_journey3_team_comparison_multiselect_and_empty_state() -> None:
    team = _run_app_file("app/pages/team_comparison.py")
    assert not team.exception
    assert not team.error
    assert len(team.multiselect[0].value) == 10

    # Empty team selection yields clean info message, no crash
    team.multiselect[0].set_value([]).run(timeout=30)
    assert not team.exception
    assert any("Select at least one team" in info.value for info in team.info)

    # Subset comparison (McLaren vs Red Bull Racing)
    team.multiselect[0].set_value(["McLaren", "Red Bull Racing"]).run(timeout=30)
    assert not team.exception
    assert not team.error


def test_e2e_journey4_pit_wall_filters_and_performance() -> None:
    t0 = time.perf_counter()
    pit = _run_app_file("app/pages/pit_wall.py")
    cold_s = time.perf_counter() - t0
    assert not pit.exception
    assert not pit.error
    assert cold_s < 10.0

    # Filter by Team = McLaren and Compound = HARD
    pit.selectbox[1].select("McLaren").run(timeout=30)
    pit.selectbox[3].select("HARD").run(timeout=30)
    assert not pit.exception
    assert not pit.error

    # DEF-008: verify no raw snake_case columns leak into Pit Wall rendered dataframes
    rendered_cols = {col for df_el in pit.dataframe for col in df_el.value.columns}
    raw_leaks = rendered_cols & {
        "meeting_name",
        "stop_duration_seconds",
        "lane_duration_seconds",
        "race_sample_size",
        "avg_pit_records_per_race",
        "strategy_group",
        "band_order",
    }
    assert not raw_leaks, f"Raw SQL columns exposed in Pit Wall tables: {raw_leaks}"

    # Combined impossible filter (McLaren + Unknown/No results via Driver + Race combo) handles empty states cleanly
    monaco_opt = next(opt for opt in pit.selectbox[0].options if "Monaco" in opt)
    hul_opt = next(opt for opt in pit.selectbox[2].options if "#27" in opt)
    pit.selectbox[0].select(monaco_opt).run(timeout=30)
    pit.selectbox[2].select(hul_opt).run(timeout=30)
    assert not pit.exception
    assert not pit.error

    # Cached warm rerun should be well under 3s target
    t1 = time.perf_counter()
    pit_warm = _run_app_file("app/pages/pit_wall.py")
    warm_s = time.perf_counter() - t1
    assert not pit_warm.exception
    assert warm_s < 3.0
