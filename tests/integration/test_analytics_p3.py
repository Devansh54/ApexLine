"""PostgreSQL integration tests validating all P3 views, Q01-Q26 SQL queries, and P4 contracts."""

from __future__ import annotations

import pandas as pd
import pytest
from sqlalchemy import inspect, text

from src.analytics.contracts import (
    get_driver_kpis,
    get_driver_race_history,
    get_driver_selector,
    get_fastest_stationary_stops,
    get_longest_valid_stints,
    get_pit_stops_per_race,
    get_race_classification,
    get_race_pit_stops,
    get_race_selector,
    get_race_tyre_stints,
    get_race_weather,
    get_season_summary,
    get_season_winners,
    get_team_comparison,
)
from src.analytics.query_runner import apply_views, get_query_sql, list_queries, run_query
from src.config import Settings
from src.database.connection import create_db_engine


@pytest.fixture(scope="module")
def pg_engine():
    engine = create_db_engine(Settings.from_env())
    apply_views(engine)
    yield engine
    engine.dispose()


def test_p3_analytics_views_exist_and_idempotent(pg_engine) -> None:
    apply_views(pg_engine)
    expected_views = {
        "v_gp_race_sessions",
        "v_race_results_analytics",
        "v_pit_stops_analytics",
        "v_tyre_stints_analytics",
        "v_race_weather_analytics",
    }
    existing_views = set(inspect(pg_engine).get_view_names())
    assert expected_views.issubset(existing_views)


def test_q01_to_q07_calendar_and_session_queries(pg_engine) -> None:
    q01 = run_query(1, engine=pg_engine)
    assert len(q01) == 24
    assert list(q01["round_number"]) == list(range(1, 25))
    assert "Pre-Season Testing" not in set(q01["meeting_name"])

    q02 = run_query(2, engine=pg_engine)
    assert int(q02["weekend_count"].sum()) == 24
    assert set(q02["circuit_type"]) == {"Permanent", "Temporary - Street", "Temporary - Road"}

    q03 = run_query(3, engine=pg_engine)
    assert len(q03) == 6
    assert q03["meeting_key"].is_unique

    q04_monaco = run_query(4, {"meeting_name": "Monaco Grand Prix"}, engine=pg_engine)
    assert len(q04_monaco) == 5
    assert "Race" in set(q04_monaco["session_name"])
    assert q04_monaco["date_start"].is_monotonic_increasing

    q04_empty = run_query(4, {"meeting_name": "NonExistent GP"}, engine=pg_engine)
    assert q04_empty.empty

    q05 = run_query(5, engine=pg_engine)
    counts_by_country = dict(zip(q05["country_name"], q05["grand_prix_count"]))
    assert counts_by_country == {"United States": 3, "Italy": 2}

    q06 = run_query(6, engine=pg_engine)
    assert len(q06) == 1
    assert float(q06.iloc[0]["duration_minutes"]) > 0

    q07 = run_query(7, engine=pg_engine)
    assert len(q07) == 24
    assert pd.isna(q07.iloc[0]["days_since_previous_race"])
    assert (q07.iloc[1:]["days_since_previous_race"] > 0).all()


def test_q08_to_q15_driver_and_team_performance_queries(pg_engine) -> None:
    q08 = run_query(8, engine=pg_engine)
    assert len(q08) == 24
    assert q08["session_key"].is_unique
    assert q08.iloc[0]["meeting_name"] == "Australian Grand Prix"
    assert int(q08.iloc[0]["driver_number"]) == 4

    q09 = run_query(9, engine=pg_engine)
    assert int(q09["race_wins"].sum()) == 24
    assert q09["race_wins"].is_monotonic_decreasing

    q10 = run_query(10, engine=pg_engine)
    assert len(q10) == 10
    assert int(q10["podium_finishes"].sum()) == 72
    assert (q10["podium_finishes"] >= 0).all()

    q11 = run_query(11, engine=pg_engine)
    assert len(q11) == 50
    assert bool(q11["dnf"].all())
    assert "team_dnf_count" in q11.columns

    q12 = run_query(12, engine=pg_engine)
    assert set(q12["driver_number"]) == {22, 30}
    assert (q12["team_count"] == 2).all()

    q13 = run_query(13, engine=pg_engine)
    assert (q13["classified_races"] >= 10).all()
    assert 7 not in set(q13["driver_number"])  # Jack Doohan had <10 classified races
    assert q13["average_finish_position"].is_monotonic_increasing

    q14_hul = run_query(14, {"driver_number": 27}, engine=pg_engine)
    assert len(q14_hul) == 24
    q14_law = run_query(14, {"driver_number": 30}, engine=pg_engine)
    assert {"Red Bull Racing", "Racing Bulls"}.issubset(set(q14_law["team_name"]))
    assert run_query(14, {"driver_number": -1}, engine=pg_engine).empty

    q15 = run_query(15, engine=pg_engine)
    assert len(q15) == 10
    assert int(q15["top_10_finishes"].sum()) == 240  # 24 races * 10 top-10 spots


def test_q16_to_q22_pit_stop_and_tyre_strategy_queries(pg_engine) -> None:
    q16 = run_query(16, engine=pg_engine)
    assert len(q16) == 10
    assert q16["stop_duration_seconds"].notna().all()
    assert q16["stop_duration_seconds"].is_monotonic_increasing
    assert (q16["stop_duration_seconds"] <= q16["lane_duration_seconds"]).all()

    q17 = run_query(17, engine=pg_engine)
    assert len(q17) == 10
    assert list(q17["crew_rank"]) == list(range(1, 11))
    assert (q17["measured_stops"] >= 10).all()
    assert q17["avg_stop_duration_seconds"].is_monotonic_increasing

    q18 = run_query(18, engine=pg_engine)
    assert len(q18) == 24
    assert int(q18["total_pit_records"].sum()) == 821
    assert q18["total_pit_records"].is_monotonic_decreasing

    q19 = run_query(19, engine=pg_engine)
    assert q19["session_key"].nunique() == 24
    assert (q19["total_valid_laps"] > 0).all()
    assert (q19["usage_rank_by_laps"] == 1).all()

    q20 = run_query(20, engine=pg_engine)
    assert len(q20) == 10
    assert (q20["stint_laps"] >= 1).all()
    assert q20.iloc[0]["stint_laps"] == 72

    q21 = run_query(21, engine=pg_engine)
    assert set(q21["strategy_group"]) == {"0-stop", "1-stop", "2-stop", "3+-stop"}
    assert int(q21["total_entries"].sum()) == 479

    q22 = run_query(22, engine=pg_engine)
    assert len(q22) == 24
    assert q22.iloc[0]["opening_tyre_compound"] == "INTERMEDIATE"
    assert "Not Available" not in set(q22["opening_tyre_compound"])


def test_q23_to_q26_weather_queries(pg_engine) -> None:
    q23 = run_query(23, engine=pg_engine)
    assert len(q23) == 5
    assert q23["avg_track_temp"].is_monotonic_decreasing
    assert (q23["observation_count"] > 0).all()

    q24 = run_query(24, engine=pg_engine)
    assert len(q24) == 6
    assert bool(q24["had_rain"].all())

    q25 = run_query(25, engine=pg_engine)
    assert set(q25["race_condition"]) == {"Wet", "Dry"}
    assert int(q25["race_sample_size"].sum()) == 24
    assert int(q25["total_pit_records"].sum()) == 821

    q26 = run_query(26, engine=pg_engine)
    assert list(q26["track_temperature_band"]) == ["Below 30°C", "30-40°C", "Above 40°C"]
    assert int(q26["race_count"].sum()) == 24
    assert int(q26["total_pit_records"].sum()) == 821


def test_all_p4_ui_contracts_and_filters(pg_engine) -> None:
    summary = get_season_summary(2025, engine=pg_engine)
    assert len(summary) == 1
    assert int(summary.iloc[0]["total_races"]) == 24
    assert int(summary.iloc[0]["unique_winners"]) == 4
    assert int(summary.iloc[0]["total_pit_records"]) == 821

    winners = get_season_winners(2025, engine=pg_engine)
    assert len(winners) == 24
    assert winners["team_colour"].notna().all()

    races = get_race_selector(2025, engine=pg_engine)
    assert len(races) == 24
    first_sk = int(races.iloc[0]["session_key"])

    assert len(get_race_classification(first_sk, engine=pg_engine)) == 20
    assert not get_race_pit_stops(first_sk, engine=pg_engine).empty
    assert len(get_race_weather(first_sk, engine=pg_engine)) == 1
    assert not get_race_tyre_stints(first_sk, engine=pg_engine).empty
    assert get_race_classification(-1, engine=pg_engine).empty

    drivers = get_driver_selector(engine=pg_engine)
    assert len(drivers) == 21
    kpis_law = get_driver_kpis(30, 2025, engine=pg_engine)
    assert int(kpis_law.iloc[0]["teams_raced_for"]) == 2
    hist_law = get_driver_race_history(30, 2025, engine=pg_engine)
    assert {"Red Bull Racing", "Racing Bulls"}.issubset(set(hist_law["team_name"]))

    teams = get_team_comparison(2025, engine=pg_engine)
    assert len(teams) == 10
    assert int(teams["podiums"].sum()) == 72
    assert int(teams["top_10_finishes"].sum()) == 240
    assert int(teams["dnf_count"].sum()) == 50

    stops = get_fastest_stationary_stops(limit=5, team_name="McLaren", engine=pg_engine)
    assert len(stops) == 5
    assert (stops["team_name"] == "McLaren").all()
    assert get_fastest_stationary_stops(limit=5, team_name="NoSuchTeam", engine=pg_engine).empty

    stints = get_longest_valid_stints(limit=5, compound="HARD", engine=pg_engine)
    assert len(stints) == 5
    assert (stints["compound"] == "HARD").all()

    race_pits = get_pit_stops_per_race(limit=5, engine=pg_engine)
    assert len(race_pits) == 5
    assert race_pits["total_pit_records"].is_monotonic_decreasing


def test_explain_performance_all_26_queries(pg_engine) -> None:
    with pg_engine.connect() as conn:
        for num, _ in list_queries():
            sql = get_query_sql(num)
            params = {"meeting_name": "Monaco Grand Prix"} if num == 4 else ({"driver_number": 27} if num == 14 else {})
            rows = conn.execute(text(f"EXPLAIN ANALYZE {sql}"), params).fetchall()
            exec_line = rows[-1][0]
            assert "Execution Time:" in exec_line
            ms = float(exec_line.split("Execution Time:")[1].strip().split()[0])
            assert ms < 500.0, f"Q{num:02d} took {ms}ms"
