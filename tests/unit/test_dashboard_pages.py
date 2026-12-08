"""Offline unit tests for ApexLine P4 Streamlit components, architecture boundaries, and mocked pages."""

from __future__ import annotations

import ast
import math
from pathlib import Path
import sys

import pandas as pd
import plotly.graph_objects as go
import pytest
from streamlit.testing.v1 import AppTest

from app.components.charts import (
    build_driver_position_chart,
    build_tyre_strategy_chart,
    prepare_valid_stints_for_chart,
)
from app.components.ui_helpers import (
    COMPOUND_COLORS,
    build_team_color_map,
    classify_result_status,
    format_classification_table,
    format_decimal,
    format_pit_stops_table,
    normalize_hex_color,
)
import app.data_access.analytics as analytics_data_access
import app.pages.driver_profile as driver_profile_page
import app.pages.pit_wall as pit_wall_page
import app.pages.race_explorer as race_explorer_page
import app.pages.season_dashboard as season_dashboard_page
import app.pages.team_comparison as team_comparison_page


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def _sample_data_map() -> dict[str, pd.DataFrame]:
    return {
        "get_season_summary": pd.DataFrame(
            [
                {
                    "total_races": 24,
                    "unique_winners": 4,
                    "total_stationary_stops": 650,
                    "total_pit_records": 821,
                    "fastest_stop_seconds": 1.80,
                    "fastest_stop_lane_seconds": 27.853,
                    "fastest_stop_holder": "Oscar PIASTRI - McLaren (Qatar Grand Prix)",
                }
            ]
        ),
        "get_season_winners": pd.DataFrame(
            [
                {
                    "round_number": 1,
                    "session_key": 9693,
                    "meeting_key": 1254,
                    "year": 2025,
                    "meeting_name": "Australian Grand Prix",
                    "country_name": "Australia",
                    "race_start": "2025-03-16",
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "name_acronym": "NOR",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "number_of_laps": 57,
                    "duration_seconds": 6126.3,
                    "points": 25.0,
                }
            ]
        ),
        "get_race_selector": pd.DataFrame(
            [
                {
                    "round_number": 1,
                    "session_key": 9693,
                    "meeting_key": 1254,
                    "year": 2025,
                    "meeting_name": "Australian Grand Prix",
                    "country_name": "Australia",
                    "circuit_short_name": "Melbourne",
                    "circuit_type": "Temporary - Road",
                    "race_start": "2025-03-16",
                }
            ]
        ),
        "get_race_classification": pd.DataFrame(
            [
                {
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "position": 1,
                    "number_of_laps": 57,
                    "gap_to_leader_raw": "0",
                    "points": 25.0,
                    "dnf": False,
                    "dns": False,
                    "dsq": False,
                },
                {
                    "driver_number": 30,
                    "driver_name": "Liam LAWSON",
                    "team_name": "Red Bull Racing",
                    "team_colour": "3671C6",
                    "position": None,
                    "number_of_laps": 46,
                    "gap_to_leader_raw": None,
                    "points": 0.0,
                    "dnf": True,
                    "dns": False,
                    "dsq": False,
                },
            ]
        ),
        "get_race_pit_stops": pd.DataFrame(
            [
                {
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "lap_number": 2,
                    "stop_duration_seconds": None,
                    "lane_duration_seconds": 13.3,
                },
                {
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "lap_number": 44,
                    "stop_duration_seconds": 2.41,
                    "lane_duration_seconds": 21.54,
                },
            ]
        ),
        "get_race_weather": pd.DataFrame(
            [
                {
                    "avg_air_temp": 15.8,
                    "avg_track_temp": 18.8,
                    "max_track_temp": 21.2,
                    "avg_humidity": 91.0,
                    "had_rain": True,
                    "observation_count": 178,
                    "track_temperature_band": "Below 30°C",
                }
            ]
        ),
        "get_race_tyre_stints": pd.DataFrame(
            [
                {
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "stint_number": 1,
                    "compound": "INTERMEDIATE",
                    "lap_start": 1,
                    "lap_end": 44,
                    "stint_laps": 44,
                    "tyre_age_at_start": 0,
                    "is_valid_lap_range": True,
                },
                {
                    "driver_number": 30,
                    "driver_name": "Liam LAWSON",
                    "team_name": "Red Bull Racing",
                    "stint_number": 3,
                    "compound": "INTERMEDIATE",
                    "lap_start": 3,
                    "lap_end": 1,
                    "stint_laps": None,
                    "tyre_age_at_start": 0,
                    "is_valid_lap_range": False,
                },
            ]
        ),
        "get_driver_selector": pd.DataFrame(
            [
                {
                    "driver_number": 30,
                    "full_name": "Liam LAWSON",
                    "name_acronym": "LAW",
                    "headshot_url": None,
                }
            ]
        ),
        "get_driver_kpis": pd.DataFrame(
            [
                {
                    "wins": 0,
                    "podiums": 0,
                    "dnfs": 1,
                    "dns_count": 0,
                    "dsq_count": 0,
                    "average_classified_position": float("nan"),
                    "classified_races": 0,
                    "races_entered": 2,
                    "teams_raced_for": 2,
                }
            ]
        ),
        "get_driver_race_history": pd.DataFrame(
            [
                {
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "team_name": "Red Bull Racing",
                    "team_colour": "3671C6",
                    "position": None,
                    "number_of_laps": 46,
                    "gap_to_leader_raw": None,
                    "points": 0.0,
                    "dnf": True,
                    "dns": False,
                    "dsq": False,
                },
                {
                    "round_number": 3,
                    "meeting_name": "Japanese Grand Prix",
                    "team_name": "Racing Bulls",
                    "team_colour": "6692FF",
                    "position": 17,
                    "number_of_laps": 52,
                    "gap_to_leader_raw": "+1 LAP",
                    "points": 0.0,
                    "dnf": False,
                    "dns": False,
                    "dsq": False,
                },
            ]
        ),
        "get_team_comparison": pd.DataFrame(
            [
                {
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "wins": 14,
                    "podiums": 34,
                    "top_10_finishes": 45,
                    "total_gp_points": 800.0,
                    "dnf_count": 2,
                    "dns_count": 0,
                    "dsq_count": 2,
                    "measured_stop_count": 60,
                    "avg_stop_duration_seconds": 2.35,
                    "avg_lane_duration_seconds": 21.5,
                },
                {
                    "team_name": "Alpine",
                    "team_colour": "0093CC",
                    "wins": 0,
                    "podiums": 0,
                    "top_10_finishes": 5,
                    "total_gp_points": 20.0,
                    "dnf_count": 4,
                    "dns_count": 0,
                    "dsq_count": 1,
                    "measured_stop_count": 50,
                    "avg_stop_duration_seconds": None,
                    "avg_lane_duration_seconds": 23.1,
                },
            ]
        ),
        "get_fastest_stationary_stops": pd.DataFrame(
            [
                {
                    "pit_stop_id": 1,
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "lap_number": 44,
                    "stop_duration_seconds": 2.41,
                    "lane_duration_seconds": 21.54,
                }
            ]
        ),
        "get_longest_valid_stints": pd.DataFrame(
            [
                {
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "compound": "INTERMEDIATE",
                    "stint_number": 1,
                    "lap_start": 1,
                    "lap_end": 44,
                    "stint_laps": 44,
                    "tyre_age_at_start": 0,
                }
            ]
        ),
        "get_pit_stops_per_race": pd.DataFrame(
            [
                {
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "country_name": "Australia",
                    "year": 2025,
                    "total_pit_records": 82,
                    "measured_stationary_stops": 34,
                }
            ]
        ),
    }


def _numbered_query_map() -> dict[int, pd.DataFrame]:
    return {
        21: pd.DataFrame(
            [{"strategy_group": "1-stop", "total_entries": 232, "classified_count": 214, "dnf_count": 18, "avg_classified_position": 9.16}]
        ),
        25: pd.DataFrame(
            [{"race_condition": "Wet", "race_sample_size": 6, "total_pit_records": 266, "avg_pit_records_per_race": 44.33, "total_stationary_stops": 160, "avg_stationary_stops_per_race": 26.67}]
        ),
        26: pd.DataFrame(
            [{"track_temperature_band": "Below 30°C", "band_order": 1, "race_count": 8, "total_pit_records": 289, "avg_pit_records_per_race": 36.13, "total_stationary_stops": 200, "avg_stationary_stops_per_race": 25.0}]
        ),
    }


@pytest.fixture
def mock_analytics(monkeypatch: pytest.MonkeyPatch) -> None:
    sample_data = _sample_data_map()
    numbered_data = _numbered_query_map()

    def fake_run_analytics(contract, *args, **kwargs):
        return sample_data[contract.__name__].copy()

    def fake_run_numbered(query_number: int, **params):
        return numbered_data[query_number].copy()

    for mod in (
        analytics_data_access,
        season_dashboard_page,
        race_explorer_page,
        driver_profile_page,
        team_comparison_page,
        pit_wall_page,
    ):
        if hasattr(mod, "run_analytics"):
            monkeypatch.setattr(mod, "run_analytics", fake_run_analytics)
        if hasattr(mod, "run_numbered_query"):
            monkeypatch.setattr(mod, "run_numbered_query", fake_run_numbered)


def test_ui_helpers_formatting_and_colors() -> None:
    assert normalize_hex_color("ff8000") == "#FF8000"
    assert normalize_hex_color("#3671c6") == "#3671C6"
    assert normalize_hex_color("bad") == "#6B7280"
    assert normalize_hex_color(None) == "#6B7280"

    assert format_decimal(None) == "N/A"
    assert format_decimal(float("nan")) == "N/A"
    assert format_decimal(2.3456, 3, " s") == "2.346 s"

    assert classify_result_status(pd.Series({"position": 1, "dnf": False, "dns": False, "dsq": False})) == "P1"
    assert classify_result_status(pd.Series({"position": None, "dnf": True, "dns": False, "dsq": False})) == "DNF"
    assert classify_result_status(pd.Series({"position": None, "dnf": False, "dns": True, "dsq": False})) == "DNS"
    assert classify_result_status(pd.Series({"position": None, "dnf": False, "dns": False, "dsq": True})) == "DSQ"

    cls_table = format_classification_table(_sample_data_map()["get_race_classification"])
    assert list(cls_table["Pos"]) == ["P1", "DNF"]

    pit_table = format_pit_stops_table(_sample_data_map()["get_race_pit_stops"])
    assert list(pit_table["Stationary Stop (s)"]) == ["—", "2.410"]

    colors = build_team_color_map(_sample_data_map()["get_team_comparison"])
    assert colors["McLaren"] == "#FF8000"


def test_tyre_strategy_chart_builds_horizontal_bars_and_excludes_invalid_ranges() -> None:
    sample = _sample_data_map()
    valid_df, excluded = prepare_valid_stints_for_chart(sample["get_race_tyre_stints"])
    assert len(valid_df) == 1
    assert excluded == 1

    fig, excluded_fig = build_tyre_strategy_chart(
        sample["get_race_tyre_stints"],
        sample["get_race_classification"],
    )
    assert excluded_fig == 1
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    trace = fig.data[0]
    assert trace.orientation == "h"
    assert trace.name == "INTERMEDIATE"
    assert trace.marker.color == COMPOUND_COLORS["INTERMEDIATE"]
    # DEF-002: dark text on bright green INTERMEDIATE bar for WCAG contrast
    assert trace.textfont.color == "#111827"

    # Verify contrast across SOFT (dark red -> white), MEDIUM/HARD/INTERMEDIATE (bright -> dark)
    multi_stints = pd.DataFrame(
        [
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 1, "compound": "SOFT", "lap_start": 1, "lap_end": 15, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 2, "compound": "MEDIUM", "lap_start": 16, "lap_end": 35, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 3, "compound": "HARD", "lap_start": 36, "lap_end": 50, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 4, "compound": "INTERMEDIATE", "lap_start": 51, "lap_end": 57, "tyre_age_at_start": 0, "is_valid_lap_range": True},
        ]
    )
    multi_fig, _ = build_tyre_strategy_chart(multi_stints)
    text_colors_by_compound = {t.name: t.textfont.color for t in multi_fig.data}
    assert text_colors_by_compound == {
        "SOFT": "#FFFFFF",
        "MEDIUM": "#111827",
        "HARD": "#111827",
        "INTERMEDIATE": "#111827",
    }


def test_driver_position_chart_handles_empty_or_unclassified() -> None:
    assert build_driver_position_chart(pd.DataFrame()) is None
    only_dnf = pd.DataFrame([{"round_number": 1, "position": math.nan, "team_name": "Red Bull Racing"}])
    assert build_driver_position_chart(only_dnf) is None


def test_app_has_no_openf1_or_ingestion_imports() -> None:
    app_dir = PROJECT_ROOT / "app"
    for py_file in app_dir.rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(("requests", "src.ingestion")), (
                        f"Forbidden import {alias.name} in {py_file}"
                    )
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(("requests", "src.ingestion")), (
                    f"Forbidden import-from {node.module} in {py_file}"
                )


def _run_page(page_name: str) -> AppTest:
    return AppTest.from_file(str(PROJECT_ROOT / "app" / "pages" / page_name)).run(timeout=30)


def test_all_five_pages_render_cleanly_with_mocked_data(mock_analytics: None) -> None:
    for page_name, expected_title in (
        ("season_dashboard.py", "2025 Formula 1 Season Dashboard"),
        ("race_explorer.py", "Race Explorer"),
        ("driver_profile.py", "Driver Profile"),
        ("team_comparison.py", "Team Comparison"),
        ("pit_wall.py", "Pit Wall Leaderboards"),
    ):
        app = _run_page(page_name)
        assert not app.exception, f"Exceptions on {page_name}: {app.exception}"
        assert not app.error, f"Errors on {page_name}: {app.error}"
        assert any(expected_title in t.value for t in app.title)


def test_pages_handle_database_error_without_traceback_or_secrets(monkeypatch: pytest.MonkeyPatch) -> None:
    def failing_analytics(*args, **kwargs):
        raise RuntimeError("simulated DB failure with internal_secret_token_xyz")

    monkeypatch.setattr(analytics_data_access, "run_analytics", failing_analytics)
    monkeypatch.setattr(season_dashboard_page, "run_analytics", failing_analytics)
    app = _run_page("season_dashboard.py")
    assert not app.exception
    assert len(app.error) == 1
    assert "internal_secret_token_xyz" not in app.error[0].value
    assert "apexline-postgres" in app.error[0].value
