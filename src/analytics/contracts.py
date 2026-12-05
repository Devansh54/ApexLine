"""Reusable parameterized analytics contracts for ApexLine P4 UI."""

import pandas as pd
from sqlalchemy import text

from src.config import Settings
from src.database.connection import create_db_engine


def _run_query(query: str, params: dict) -> pd.DataFrame:
    """Execute a parameterized SQL query and return a DataFrame."""
    engine = create_db_engine(Settings.from_env())
    try:
        with engine.connect() as connection:
            return pd.read_sql_query(
                text(query),
                connection,
                params=params
            )
    finally:
        engine.dispose()


def get_season_summary(year: int = 2025) -> pd.DataFrame:
    """Return season KPIs and the fastest stationary pit-stop holder."""

    query = """
        SELECT
            (
                SELECT COUNT(DISTINCT session_key)
                FROM v_gp_race_sessions
                WHERE year = :year
            ) AS total_races,

            (
                SELECT COUNT(DISTINCT driver_number)
                FROM v_race_results_analytics
                WHERE year = :year AND position = 1
            ) AS unique_winners,

            (
                SELECT COUNT(*)
                FROM v_pit_stops_analytics
                WHERE year = :year
                  AND stop_duration_seconds IS NOT NULL
            ) AS total_stationary_stops,

            (
                SELECT COUNT(*)
                FROM v_pit_stops_analytics
                WHERE year = :year
            ) AS total_pit_records,

            (
                SELECT stop_duration_seconds
                FROM v_pit_stops_analytics
                WHERE year = :year
                  AND stop_duration_seconds IS NOT NULL
                ORDER BY stop_duration_seconds ASC,
                         meeting_name,
                         driver_name
                LIMIT 1
            ) AS fastest_stop_seconds,

            (
                SELECT CONCAT(
                    driver_name, ' - ', team_name,
                    ' (', meeting_name, ')'
                )
                FROM v_pit_stops_analytics
                WHERE year = :year
                  AND stop_duration_seconds IS NOT NULL
                ORDER BY stop_duration_seconds ASC,
                         meeting_name,
                         driver_name
                LIMIT 1
            ) AS fastest_stop_holder;
    """

    return _run_query(query, {"year": year})


def get_season_winners(year: int = 2025) -> pd.DataFrame:
    """Return the Grand Prix winners for the selected season."""

    query = """
        SELECT
            meeting_key,
            year,
            meeting_name,
            driver_number,
            driver_name,
            team_name,
            points
        FROM v_race_results_analytics
        WHERE year = :year
          AND position = 1
        ORDER BY race_start;
    """

    return _run_query(query, {"year": year})

# ---------------------------------------------------------
# RACE EXPLORER CONTRACT
# ---------------------------------------------------------

def get_race_selector(year: int = 2025) -> pd.DataFrame:
    """Return Grand Prix sessions for the race selector."""

    query = """
        SELECT
            session_key,
            meeting_key,
            year,
            meeting_name,
            country_name,
            circuit_short_name,
            race_start
        FROM v_gp_race_sessions
        WHERE year = :year
        ORDER BY race_start;
    """

    return _run_query(query, {"year": year})


def get_race_classification(session_key: int) -> pd.DataFrame:
    """Return complete race classification."""

    query = """
        SELECT *
        FROM v_race_results_analytics
        WHERE session_key = :session_key
        ORDER BY position NULLS LAST, number_of_laps DESC;
    """

    return _run_query(query, {"session_key": session_key})


def get_race_pit_stops(session_key: int) -> pd.DataFrame:
    """Return pit-stop details for one race."""

    query = """
        SELECT *
        FROM v_pit_stops_analytics
        WHERE session_key = :session_key
        ORDER BY lap_number, driver_number;
    """

    return _run_query(query, {"session_key": session_key})


def get_race_weather(session_key: int) -> pd.DataFrame:
    """Return weather summary for one race."""

    query = """
        SELECT *
        FROM v_race_weather_analytics
        WHERE session_key = :session_key;
    """

    return _run_query(query, {"session_key": session_key})


def get_race_tyre_stints(session_key: int) -> pd.DataFrame:
    """Return tyre stints for horizontal stint visualization."""

    query = """
        SELECT *
        FROM v_tyre_stints_analytics
        WHERE session_key = :session_key
        ORDER BY driver_number, stint_number;
    """

    return _run_query(query, {"session_key": session_key})

# ---------------------------------------------------------
# DRIVER PROFILE CONTRACT
# ---------------------------------------------------------

def get_driver_selector() -> pd.DataFrame:
    """Return all available drivers for the selector."""

    query = """
        SELECT
            driver_number,
            full_name,
            name_acronym,
            broadcast_name,
            headshot_url
        FROM drivers
        ORDER BY full_name;
    """

    return _run_query(query, {})


def get_driver_kpis(driver_number: int, year: int = 2025) -> pd.DataFrame:
    """Return driver performance KPIs for the selected season."""

    query = """
        SELECT
            COUNT(*) FILTER (WHERE position = 1) AS wins,

            COUNT(*) FILTER (
                WHERE position BETWEEN 1 AND 3
            ) AS podiums,

            COUNT(*) FILTER (WHERE dnf = TRUE) AS dnfs,

            ROUND(
                AVG(position) FILTER (
                    WHERE position IS NOT NULL
                      AND dnf = FALSE
                      AND dns = FALSE
                      AND dsq = FALSE
                ),
                2
            ) AS average_classified_position,

            COUNT(*) AS races_entered

        FROM v_race_results_analytics
        WHERE driver_number = :driver_number
          AND year = :year;
    """

    return _run_query(
        query,
        {"driver_number": driver_number, "year": year}
    )


def get_driver_race_history(
    driver_number: int,
    year: int = 2025
) -> pd.DataFrame:
    """Return race-by-race history for the selected driver."""

    query = """
        SELECT
            meeting_key,
            year,
            meeting_name,
            driver_number,
            driver_name,
            team_name,
            position,
            number_of_laps,
            points,
            dnf,
            dns,
            dsq
        FROM v_race_results_analytics
        WHERE driver_number = :driver_number
          AND year = :year
        ORDER BY race_start;
    """

    return _run_query(
        query,
        {"driver_number": driver_number, "year": year}
    )

# ---------------------------------------------------------
# TEAM COMPARISON CONTRACT
# ---------------------------------------------------------

def get_team_comparison(year: int = 2025) -> pd.DataFrame:
    """Compare team performance and pit-stop metrics."""

    query = """
        WITH team_results AS (
            SELECT
                team_id,
                team_name,
                COUNT(*) FILTER (
                    WHERE position BETWEEN 1 AND 3
                ) AS podiums,
                COUNT(*) FILTER (
                    WHERE position BETWEEN 1 AND 10
                ) AS top_10_finishes,
                SUM(COALESCE(points, 0)) AS total_gp_points,
                COUNT(*) FILTER (WHERE dnf = TRUE) AS dnf_count
            FROM v_race_results_analytics
            WHERE year = :year
            GROUP BY team_id, team_name
        ),
        team_stops AS (
            SELECT
                team_id,
                COUNT(*) FILTER (
                    WHERE stop_duration_seconds IS NOT NULL
                ) AS measured_stop_count,
                ROUND(
                    AVG(stop_duration_seconds)::NUMERIC,
                    3
                ) AS avg_stop_duration_seconds
            FROM v_pit_stops_analytics
            WHERE year = :year
            GROUP BY team_id
        )
        SELECT
            t.team_id,
            t.team_name,
            t.default_colour AS team_colour,
            COALESCE(r.podiums, 0) AS podiums,
            COALESCE(r.top_10_finishes, 0) AS top_10_finishes,
            COALESCE(r.total_gp_points, 0) AS total_gp_points,
            COALESCE(r.dnf_count, 0) AS dnf_count,
            COALESCE(s.measured_stop_count, 0) AS measured_stop_count,
            s.avg_stop_duration_seconds
        FROM teams AS t
        LEFT JOIN team_results AS r
            ON r.team_id = t.team_id
        LEFT JOIN team_stops AS s
            ON s.team_id = t.team_id
        ORDER BY total_gp_points DESC, t.team_name;
    """

    return _run_query(query, {"year": year})

# ---------------------------------------------------------
# PIT WALL LEADERBOARDS CONTRACT
# ---------------------------------------------------------

def get_fastest_stationary_stops(
    limit: int = 10,
    session_key: int | None = None,
    driver_number: int | None = None,
    team_name: str | None = None
) -> pd.DataFrame:
    """Rank fastest measured stationary pit stops."""

    query = """
        SELECT
            session_key,
            meeting_name,
            driver_number,
            driver_name,
            team_name,
            lap_number,
            stop_duration_seconds
        FROM v_pit_stops_analytics
        WHERE stop_duration_seconds IS NOT NULL
          AND (CAST(:session_key AS BIGINT) IS NULL OR session_key = CAST(:session_key AS BIGINT))
          AND (CAST(:driver_number AS INTEGER) IS NULL OR driver_number = CAST(:driver_number AS INTEGER))
          AND (CAST(:team_name AS TEXT) IS NULL OR team_name = CAST(:team_name AS TEXT))
        ORDER BY stop_duration_seconds ASC
        LIMIT :limit;
    """

    return _run_query(
        query,
        {
            "limit": limit,
            "session_key": session_key,
            "driver_number": driver_number,
            "team_name": team_name
        }
    )


def get_longest_valid_stints(
    limit: int = 10,
    session_key: int | None = None,
    driver_number: int | None = None,
    team_name: str | None = None,
    compound: str | None = None
) -> pd.DataFrame:
    """Rank longest valid tyre stints."""

    query = """
        SELECT
            session_key,
            meeting_name,
            driver_number,
            driver_name,
            team_name,
            compound,
            stint_number,
            lap_start,
            lap_end,
            stint_laps
        FROM v_tyre_stints_analytics
        WHERE is_valid_lap_range = TRUE
          AND stint_laps IS NOT NULL
          AND (CAST(:session_key AS BIGINT) IS NULL OR session_key = CAST(:session_key AS BIGINT))
          AND (CAST(:driver_number AS INTEGER) IS NULL OR driver_number = CAST(:driver_number AS INTEGER))
          AND (CAST(:team_name AS TEXT) IS NULL OR team_name = CAST(:team_name AS TEXT))
          AND (CAST(:compound AS TEXT) IS NULL OR compound = CAST(:compound AS TEXT))
        ORDER BY stint_laps DESC
        LIMIT :limit;
    """

    return _run_query(
        query,
        {
            "limit": limit,
            "session_key": session_key,
            "driver_number": driver_number,
            "team_name": team_name,
            "compound": compound
        }
    )


def get_pit_stops_per_race(
    limit: int = 10,
    session_key: int | None = None,
    driver_number: int | None = None,
    team_name: str | None = None
) -> pd.DataFrame:
    """Rank races by pit-stop records."""

    query = """
        SELECT
            session_key,
            meeting_name,
            year,
            COUNT(*) AS total_pit_records,
            COUNT(*) FILTER (
                WHERE stop_duration_seconds IS NOT NULL
            ) AS measured_stationary_stops
        FROM v_pit_stops_analytics
        WHERE (CAST(:session_key AS BIGINT) IS NULL OR session_key = CAST(:session_key AS BIGINT))
          AND (CAST(:driver_number AS INTEGER) IS NULL OR driver_number = CAST(:driver_number AS INTEGER))
          AND (CAST(:team_name AS TEXT) IS NULL OR team_name = CAST(:team_name AS TEXT))
        GROUP BY session_key, meeting_name, year
        ORDER BY total_pit_records DESC, meeting_name
        LIMIT :limit;
    """

    return _run_query(
        query,
        {
            "limit": limit,
            "session_key": session_key,
            "driver_number": driver_number,
            "team_name": team_name
        }
    )
