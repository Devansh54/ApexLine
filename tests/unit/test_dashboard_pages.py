"""UI smoke tests for all five ApexLine Streamlit dashboard pages."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from app.data_access import analytics as analytics_data_access


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def mock_analytics(monkeypatch):
    """Provide sample DataFrames instead of requiring database queries."""

    sample_data = {
        "get_season_summary": pd.DataFrame(
            [
                {
                    "total_races": 24,
                    "unique_winners": 4,
                    "total_stationary_stops": 702,
                    "total_pit_records": 821,
                    "fastest_stop_seconds": 1.8,
                    "fastest_stop_holder": "Example Driver",
                }
            ]
        ),
        "get_season_winners": pd.DataFrame(
            [
                {
                    "driver_name": "Example Driver",
                    "meeting_name": "Australian Grand Prix",
                },
                {
                    "driver_name": "Example Driver",
                    "meeting_name": "Chinese Grand Prix",
                },
            ]
        ),
        "get_race_selector": pd.DataFrame(
            [
                {
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "country_name": "Australia",
                    "circuit_short_name": "Melbourne",
                }
            ]
        ),
        "get_race_classification": pd.DataFrame(
            [
                {
                    "driver_name": "Example Driver",
                    "points": 25,
                    "team_name": "Example Team",
                }
            ]
        ),
        "get_race_pit_stops": pd.DataFrame(
            [
                {
                    "driver_name": "Example Driver",
                    "stop_duration_seconds": 2.4,
                    "team_name": "Example Team",
                }
            ]
        ),
        "get_race_weather": pd.DataFrame(
            [
                {
                    "avg_air_temp": 25.0,
                    "avg_track_temp": 35.0,
                    "avg_humidity": 60.0,
                    "had_rain": False,
                    "track_temperature_band": "Warm",
                }
            ]
        ),
        "get_race_tyre_stints": pd.DataFrame(
            [
                {
                    "compound": "MEDIUM",
                    "stint_laps": 20,
                    "team_name": "Example Team",
                }
            ]
        ),
        "get_driver_selector": pd.DataFrame(
            [
                {
                    "driver_number": 1,
                    "full_name": "Example Driver",
                    "name_acronym": "EXA",
                    "headshot_url": None,
                }
            ]
        ),
        "get_driver_kpis": pd.DataFrame(
            [
                {
                    "wins": 5,
                    "podiums": 10,
                    "dnfs": 1,
                    "races_entered": 20,
                    "dns_count": 0,
                    "dsq_count": 0,
                    "average_classified_position": 3.5,
                    "teams_raced_for": 1,
                }
            ]
        ),
        "get_driver_race_history": pd.DataFrame(
            [
                {
                    "meeting_name": "Australian Grand Prix",
                    "round_number": 1,
                    "points": 25,
                    "position": 1,
                },
                {
                    "meeting_name": "Chinese Grand Prix",
                    "round_number": 2,
                    "points": 18,
                    "position": 2,
                },
            ]
        ),
        "get_team_comparison": pd.DataFrame(
            [
                {
                    "team_name": "Example Team",
                    "team_colour": "FF8000",
                    "total_gp_points": 100,
                    "wins": 5,
                    "podiums": 10,
                    "avg_stop_duration_seconds": 2.5,
                    "dnf_count": 1,
                    "dns_count": 0,
                    "dsq_count": 0,
                },
                {
                    "team_name": "Second Team",
                    "team_colour": "00AEEF",
                    "total_gp_points": 80,
                    "wins": 3,
                    "podiums": 7,
                    "avg_stop_duration_seconds": 2.7,
                    "dnf_count": 2,
                    "dns_count": 0,
                    "dsq_count": 0,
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
                    "race_start": "2025-03-16",
                    "driver_number": 1,
                    "driver_name": "Example Driver",
                    "team_name": "Example Team",
                    "team_colour": "FF8000",
                    "lap_number": 10,
                    "stop_duration_seconds": 1.8,
                    "lane_duration_seconds": 20.0,
                }
            ]
        ),
        "get_longest_valid_stints": pd.DataFrame(
            [
                {
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "race_start": "2025-03-16",
                    "driver_number": 1,
                    "driver_name": "Example Driver",
                    "team_name": "Example Team",
                    "team_colour": "FF8000",
                    "compound": "HARD",
                    "stint_number": 1,
                    "lap_start": 1,
                    "lap_end": 30,
                    "stint_laps": 30,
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
                    "race_start": "2025-03-16",
                    "total_pit_records": 30,
                    "measured_stationary_stops": 25,
                }
            ]
        ),
    }

    def fake_run_analytics(contract, *args, **kwargs):
        """Return sample data for the requested analytics contract."""
        contract_name = contract.__name__

        if contract_name not in sample_data:
            raise AssertionError(
                f"No sample data configured for {contract_name}"
            )

        return sample_data[contract_name].copy()

    monkeypatch.setattr(
        analytics_data_access,
        "run_analytics",
        fake_run_analytics,
    )


def run_dashboard_page(page_name):
    """Run a Streamlit page using AppTest."""
    page_path = PROJECT_ROOT / "app" / "pages" / page_name

    return AppTest.from_file(str(page_path)).run(timeout=30)


def test_season_dashboard_renders(mock_analytics):
    app = run_dashboard_page("season_dashboard.py")

    assert len(app.exception) == 0
    assert any(
        "2025 Formula 1 Season Dashboard" in title.value
        for title in app.title
    )


def test_race_explorer_renders(mock_analytics):
    app = run_dashboard_page("race_explorer.py")

    assert len(app.exception) == 0
    assert any(
        "Race Explorer" in title.value
        for title in app.title
    )


def test_driver_profile_renders(mock_analytics):
    app = run_dashboard_page("driver_profile.py")

    assert len(app.exception) == 0
    assert any(
        "Driver Profile" in title.value
        for title in app.title
    )


def test_team_comparison_renders(mock_analytics):
    app = run_dashboard_page("team_comparison.py")

    assert len(app.exception) == 0
    assert any(
        "Team Comparison" in title.value
        for title in app.title
    )


def test_pit_wall_renders(mock_analytics):
    app = run_dashboard_page("pit_wall.py")

    assert len(app.exception) == 0
    assert any(
        "Pit Wall Leaderboards" in title.value
        for title in app.title
    )