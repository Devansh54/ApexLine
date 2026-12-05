import pytest

from src.analytics.query_runner import list_queries, run_query


def test_all_26_queries_are_registered():
    queries = list_queries()

    assert len(queries) == 26


def test_query_numbers_are_sequential():
    queries = list_queries()

    numbers = [number for number, title in queries]

    assert numbers == list(range(1, 27))


def test_all_query_titles_are_present():
    queries = list_queries()

    titles = [title for number, title in queries]

    assert "Grand Prix Calendar" in titles
    assert "Grand Prix Winners" in titles
    assert "Fastest Stationary Pit Stops" in titles
    assert "Wet vs Dry Race Pit Stop Comparison" in titles


@pytest.mark.parametrize("query_number", [0, 27, -1])
def test_invalid_query_number_is_rejected(query_number):
    with pytest.raises(ValueError):
        run_query(query_number)


def test_query_titles_are_not_empty():
    queries = list_queries()

    assert all(title.strip() for number, title in queries)
import pandas as pd

from src.analytics.contracts import (
    get_season_summary,
    get_season_winners,
    get_race_selector,
    get_race_classification,
    get_race_pit_stops,
    get_race_weather,
    get_race_tyre_stints,
    get_driver_selector,
    get_driver_kpis,
    get_driver_race_history,
    get_team_comparison,
    get_fastest_stationary_stops,
    get_longest_valid_stints,
    get_pit_stops_per_race,
)


def test_season_dashboard_contracts():
    assert isinstance(get_season_summary(), pd.DataFrame)
    assert isinstance(get_season_winners(), pd.DataFrame)


def test_race_explorer_contracts():
    assert isinstance(get_race_selector(), pd.DataFrame)
    assert isinstance(get_race_classification(-1), pd.DataFrame)
    assert isinstance(get_race_pit_stops(-1), pd.DataFrame)
    assert isinstance(get_race_weather(-1), pd.DataFrame)
    assert isinstance(get_race_tyre_stints(-1), pd.DataFrame)


def test_driver_profile_contracts():
    assert isinstance(get_driver_selector(), pd.DataFrame)
    assert isinstance(get_driver_kpis(4), pd.DataFrame)
    assert isinstance(get_driver_race_history(4), pd.DataFrame)


def test_team_comparison_contract():
    assert isinstance(get_team_comparison(), pd.DataFrame)


def test_pit_wall_leaderboard_contracts():
    assert isinstance(get_fastest_stationary_stops(), pd.DataFrame)
    assert isinstance(get_longest_valid_stints(), pd.DataFrame)
    assert isinstance(get_pit_stops_per_race(), pd.DataFrame)
