"""Offline unit tests for P3 SQL analytics registry, query parsing, and input validation."""

from __future__ import annotations

from pathlib import Path
import pytest

from src.analytics.contracts import (
    get_fastest_stationary_stops,
    get_longest_valid_stints,
    get_pit_stops_per_race,
)
from src.analytics.query_runner import get_query_sql, list_queries, run_query


def test_all_26_queries_are_registered() -> None:
    queries = list_queries()
    assert len(queries) == 26
    assert [number for number, _ in queries] == list(range(1, 27))
    assert all(title.strip() for _, title in queries)


def test_expected_query_topics_present() -> None:
    titles = dict(list_queries())
    assert "Calendar" in titles[1]
    assert "Sprint" in titles[3]
    assert "Sessions" in titles[4]
    assert "DNF" in titles[11]
    assert "More Than One Team" in titles[12]
    assert "Average Finishing Position" in titles[13]
    assert "Driver Race History" in titles[14]
    assert "Fastest Stationary Pit Stops" in titles[16]
    assert "Most Used Tyre Compound" in titles[19]
    assert "Strategy Comparison" in titles[21]
    assert "Hottest Races" in titles[23]
    assert "Wet Races" in titles[24]
    assert "Temperature Band" in titles[26]


@pytest.mark.parametrize("query_number", [0, 27, -1, True])
def test_invalid_query_number_is_rejected(query_number: int) -> None:
    with pytest.raises(ValueError):
        run_query(query_number)


def test_parameterized_queries_use_bound_parameters() -> None:
    q04_sql = get_query_sql(4)
    q14_sql = get_query_sql(14)
    assert ":meeting_name" in q04_sql
    assert ":driver_number" in q14_sql


@pytest.mark.parametrize("bad_limit", [0, -5, True])
def test_contract_limit_validation_rejects_non_positive(bad_limit: int) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        get_fastest_stationary_stops(limit=bad_limit)
    with pytest.raises(ValueError, match="positive integer"):
        get_longest_valid_stints(limit=bad_limit)
    with pytest.raises(ValueError, match="positive integer"):
        get_pit_stops_per_race(limit=bad_limit)


def test_report_generator_import_does_not_create_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    import importlib
    import src.analytics.report_generator as rg

    importlib.reload(rg)
    assert not (tmp_path / "data" / "analytics").exists()
