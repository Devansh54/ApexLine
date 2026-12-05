import pandas as pd
import pytest
from sqlalchemy import inspect

from src.analytics.query_runner import list_queries, run_query
from src.config import Settings
from src.database.connection import create_db_engine


@pytest.fixture(scope="module")
def pg_engine():
    engine = create_db_engine(Settings.from_env())
    yield engine
    engine.dispose()


def test_p3_analytics_views_exist(pg_engine):
    expected_views = {
        "v_gp_race_sessions",
        "v_race_results_analytics",
        "v_pit_stops_analytics",
        "v_tyre_stints_analytics",
        "v_race_weather_analytics",
    }

    existing_views = set(inspect(pg_engine).get_view_names())

    assert expected_views.issubset(existing_views)


def test_p3_all_26_queries_are_available():
    queries = list_queries()

    assert len(queries) == 26
    assert [number for number, title in queries] == list(range(1, 27))


@pytest.mark.parametrize("query_number", range(1, 27))
def test_p3_query_returns_dataframe(query_number):
    result = run_query(query_number)

    assert isinstance(result, pd.DataFrame)
