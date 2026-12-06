"""Reusable parameterized analytics contracts for ApexLine P4 UI."""

from __future__ import annotations

from typing import Any, Optional

import pandas as pd
from sqlalchemy import Engine, text

from src.config import Settings
from src.database.connection import create_db_engine


def _validate_limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError(f"limit must be a positive integer, got {limit!r}")
    return limit


def _run_query(
    query: str,
    params: dict[str, Any],
    *,
    engine: Optional[Engine] = None,
) -> pd.DataFrame:
    """Execute a parameterized SQL query and return a DataFrame."""
    owns_engine = engine is None
    db_engine = engine or create_db_engine(Settings.from_env())
    try:
        with db_engine.connect() as connection:
            return pd.read_sql_query(text(query), connection, params=params)
    finally:
        if owns_engine:
            db_engine.dispose()


# ---------------------------------------------------------
# SEASON DASHBOARD CONTRACT
# ---------------------------------------------------------


def get_season_summary(year: int = 2025, *, engine: Optional[Engine] = None) -> pd.DataFrame:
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
                WHERE year = :year AND position = 1 AND dsq = FALSE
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
                  AND stop_duration_seconds > 0
                ORDER BY stop_duration_seconds ASC,
                         lane_duration_seconds ASC NULLS LAST,
                         pit_stop_id ASC
                LIMIT 1
            ) AS fastest_stop_seconds,
            (
                SELECT lane_duration_seconds
                FROM v_pit_stops_analytics
                WHERE year = :year
                  AND stop_duration_seconds IS NOT NULL
                  AND stop_duration_seconds > 0
                ORDER BY stop_duration_seconds ASC,
                         lane_duration_seconds ASC NULLS LAST,
                         pit_stop_id ASC
                LIMIT 1
            ) AS fastest_stop_lane_seconds,
            (
                SELECT CONCAT(
                    driver_name, ' - ', team_name,
                    ' (', meeting_name, ')'
                )
                FROM v_pit_stops_analytics
                WHERE year = :year
                  AND stop_duration_seconds IS NOT NULL
                  AND stop_duration_seconds > 0
                ORDER BY stop_duration_seconds ASC,
                         lane_duration_seconds ASC NULLS LAST,
                         pit_stop_id ASC
                LIMIT 1
            ) AS fastest_stop_holder;
    """
    return _run_query(query, {"year": year}, engine=engine)


def get_season_winners(year: int = 2025, *, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Return the Grand Prix winners in chronological order for the selected season."""
    query = """
        SELECT
            round_number,
            session_key,
            meeting_key,
            year,
            meeting_name,
            country_name,
            race_start,
            driver_number,
            driver_name,
            name_acronym,
            team_name,
            team_colour,
            number_of_laps,
            duration_seconds,
            points
        FROM v_race_results_analytics
        WHERE year = :year
          AND position = 1
          AND dsq = FALSE
        ORDER BY race_start ASC, session_key ASC;
    """
    return _run_query(query, {"year": year}, engine=engine)


# ---------------------------------------------------------
# RACE EXPLORER CONTRACT
# ---------------------------------------------------------


def get_race_selector(year: int = 2025, *, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Return Grand Prix sessions in calendar order for the race selector."""
    query = """
        SELECT
            round_number,
            session_key,
            meeting_key,
            year,
            meeting_name,
            country_name,
            circuit_short_name,
            circuit_type,
            race_start
        FROM v_gp_race_sessions
        WHERE year = :year
        ORDER BY race_start ASC, session_key ASC;
    """
    return _run_query(query, {"year": year}, engine=engine)


def get_race_classification(session_key: int, *, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Return complete race classification ordered by position and laps completed."""
    query = """
        SELECT *
        FROM v_race_results_analytics
        WHERE session_key = :session_key
        ORDER BY position ASC NULLS LAST, number_of_laps DESC NULLS LAST, driver_number ASC;
    """
    return _run_query(query, {"session_key": session_key}, engine=engine)


def get_race_pit_stops(session_key: int, *, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Return pit-stop details for one Grand Prix race."""
    query = """
        SELECT *
        FROM v_pit_stops_analytics
        WHERE session_key = :session_key
        ORDER BY lap_number ASC, date_utc ASC, driver_number ASC;
    """
    return _run_query(query, {"session_key": session_key}, engine=engine)


def get_race_weather(session_key: int, *, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Return weather summary for one Grand Prix race."""
    query = """
        SELECT *
        FROM v_race_weather_analytics
        WHERE session_key = :session_key;
    """
    return _run_query(query, {"session_key": session_key}, engine=engine)


def get_race_tyre_stints(session_key: int, *, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Return tyre stints for horizontal stint visualization."""
    query = """
        SELECT *
        FROM v_tyre_stints_analytics
        WHERE session_key = :session_key
        ORDER BY driver_number ASC, stint_number ASC;
    """
    return _run_query(query, {"session_key": session_key}, engine=engine)


# ---------------------------------------------------------
# DRIVER PROFILE CONTRACT
# ---------------------------------------------------------


def get_driver_selector(*, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Return all available drivers for the selector."""
    query = """
        SELECT
            driver_number,
            full_name,
            first_name,
            last_name,
            name_acronym,
            broadcast_name,
            headshot_url
        FROM drivers
        ORDER BY full_name ASC;
    """
    return _run_query(query, {}, engine=engine)


def get_driver_kpis(
    driver_number: int,
    year: int = 2025,
    *,
    engine: Optional[Engine] = None,
) -> pd.DataFrame:
    """Return driver performance KPIs for the selected season."""
    query = """
        SELECT
            COUNT(*) FILTER (WHERE position = 1 AND dsq = FALSE) AS wins,
            COUNT(*) FILTER (WHERE position BETWEEN 1 AND 3 AND dsq = FALSE) AS podiums,
            COUNT(*) FILTER (WHERE dnf = TRUE) AS dnfs,
            COUNT(*) FILTER (WHERE dns = TRUE) AS dns_count,
            COUNT(*) FILTER (WHERE dsq = TRUE) AS dsq_count,
            ROUND(
                AVG(position) FILTER (
                    WHERE position IS NOT NULL
                      AND dns = FALSE
                      AND dsq = FALSE
                )::NUMERIC,
                2
            ) AS average_classified_position,
            COUNT(*) FILTER (
                WHERE position IS NOT NULL
                  AND dns = FALSE
                  AND dsq = FALSE
            ) AS classified_races,
            COUNT(*) AS races_entered,
            COUNT(DISTINCT team_id) AS teams_raced_for
        FROM v_race_results_analytics
        WHERE driver_number = :driver_number
          AND year = :year;
    """
    return _run_query(query, {"driver_number": driver_number, "year": year}, engine=engine)


def get_driver_race_history(
    driver_number: int,
    year: int = 2025,
    *,
    engine: Optional[Engine] = None,
) -> pd.DataFrame:
    """Return chronological race-by-race history for the selected driver."""
    query = """
        SELECT
            round_number,
            session_key,
            meeting_key,
            year,
            meeting_name,
            country_name,
            race_start,
            driver_number,
            driver_name,
            team_name,
            team_colour,
            position,
            number_of_laps,
            points,
            duration_seconds,
            gap_to_leader_raw,
            dnf,
            dns,
            dsq
        FROM v_race_results_analytics
        WHERE driver_number = :driver_number
          AND year = :year
        ORDER BY race_start ASC, session_key ASC;
    """
    return _run_query(query, {"driver_number": driver_number, "year": year}, engine=engine)


# ---------------------------------------------------------
# TEAM COMPARISON CONTRACT
# ---------------------------------------------------------


def get_team_comparison(year: int = 2025, *, engine: Optional[Engine] = None) -> pd.DataFrame:
    """Compare team performance, reliability, and pit-stop metrics."""
    query = """
        WITH team_results AS (
            SELECT
                team_id,
                COUNT(*) FILTER (WHERE position = 1 AND dsq = FALSE) AS wins,
                COUNT(*) FILTER (WHERE position BETWEEN 1 AND 3 AND dsq = FALSE) AS podiums,
                COUNT(*) FILTER (WHERE position BETWEEN 1 AND 10 AND dsq = FALSE) AS top_10_finishes,
                COALESCE(SUM(points) FILTER (WHERE dsq = FALSE), 0) AS total_gp_points,
                COUNT(*) FILTER (WHERE dnf = TRUE) AS dnf_count,
                COUNT(*) FILTER (WHERE dns = TRUE) AS dns_count,
                COUNT(*) FILTER (WHERE dsq = TRUE) AS dsq_count
            FROM v_race_results_analytics
            WHERE year = :year
            GROUP BY team_id
        ),
        team_stops AS (
            SELECT
                team_id,
                COUNT(*) FILTER (WHERE stop_duration_seconds IS NOT NULL) AS measured_stop_count,
                ROUND(AVG(stop_duration_seconds)::NUMERIC, 3) AS avg_stop_duration_seconds,
                ROUND(AVG(lane_duration_seconds)::NUMERIC, 3) AS avg_lane_duration_seconds
            FROM v_pit_stops_analytics
            WHERE year = :year
            GROUP BY team_id
        )
        SELECT
            t.team_id,
            t.team_name,
            t.default_colour AS team_colour,
            COALESCE(r.wins, 0) AS wins,
            COALESCE(r.podiums, 0) AS podiums,
            COALESCE(r.top_10_finishes, 0) AS top_10_finishes,
            COALESCE(r.total_gp_points, 0) AS total_gp_points,
            COALESCE(r.dnf_count, 0) AS dnf_count,
            COALESCE(r.dns_count, 0) AS dns_count,
            COALESCE(r.dsq_count, 0) AS dsq_count,
            COALESCE(s.measured_stop_count, 0) AS measured_stop_count,
            s.avg_stop_duration_seconds,
            s.avg_lane_duration_seconds
        FROM teams AS t
        LEFT JOIN team_results AS r
            ON r.team_id = t.team_id
        LEFT JOIN team_stops AS s
            ON s.team_id = t.team_id
        ORDER BY total_gp_points DESC, podiums DESC, t.team_name ASC;
    """
    return _run_query(query, {"year": year}, engine=engine)


# ---------------------------------------------------------
# PIT WALL LEADERBOARDS & STRATEGY CONTRACTS
# ---------------------------------------------------------


def get_fastest_stationary_stops(
    limit: int = 10,
    session_key: int | None = None,
    driver_number: int | None = None,
    team_name: str | None = None,
    *,
    engine: Optional[Engine] = None,
) -> pd.DataFrame:
    """Rank fastest measured stationary pit stops with optional filters."""
    safe_limit = _validate_limit(limit)
    query = """
        SELECT
            pit_stop_id,
            session_key,
            round_number,
            meeting_name,
            race_start,
            driver_number,
            driver_name,
            team_name,
            team_colour,
            lap_number,
            stop_duration_seconds,
            lane_duration_seconds
        FROM v_pit_stops_analytics
        WHERE stop_duration_seconds IS NOT NULL
          AND stop_duration_seconds > 0
          AND (CAST(:session_key AS BIGINT) IS NULL OR session_key = CAST(:session_key AS BIGINT))
          AND (CAST(:driver_number AS INTEGER) IS NULL OR driver_number = CAST(:driver_number AS INTEGER))
          AND (CAST(:team_name AS TEXT) IS NULL OR team_name = CAST(:team_name AS TEXT))
        ORDER BY stop_duration_seconds ASC, lane_duration_seconds ASC NULLS LAST, pit_stop_id ASC
        LIMIT :limit;
    """
    return _run_query(
        query,
        {
            "limit": safe_limit,
            "session_key": session_key,
            "driver_number": driver_number,
            "team_name": team_name,
        },
        engine=engine,
    )


def get_longest_valid_stints(
    limit: int = 10,
    session_key: int | None = None,
    driver_number: int | None = None,
    team_name: str | None = None,
    compound: str | None = None,
    *,
    engine: Optional[Engine] = None,
) -> pd.DataFrame:
    """Rank longest valid tyre stints with optional filters."""
    safe_limit = _validate_limit(limit)
    query = """
        SELECT
            session_key,
            round_number,
            meeting_name,
            race_start,
            driver_number,
            driver_name,
            team_name,
            team_colour,
            compound,
            stint_number,
            lap_start,
            lap_end,
            stint_laps,
            tyre_age_at_start
        FROM v_tyre_stints_analytics
        WHERE is_valid_lap_range = TRUE
          AND stint_laps IS NOT NULL
          AND (CAST(:session_key AS BIGINT) IS NULL OR session_key = CAST(:session_key AS BIGINT))
          AND (CAST(:driver_number AS INTEGER) IS NULL OR driver_number = CAST(:driver_number AS INTEGER))
          AND (CAST(:team_name AS TEXT) IS NULL OR team_name = CAST(:team_name AS TEXT))
          AND (CAST(:compound AS TEXT) IS NULL OR compound = CAST(:compound AS TEXT))
        ORDER BY stint_laps DESC, race_start ASC, driver_number ASC
        LIMIT :limit;
    """
    return _run_query(
        query,
        {
            "limit": safe_limit,
            "session_key": session_key,
            "driver_number": driver_number,
            "team_name": team_name,
            "compound": compound,
        },
        engine=engine,
    )


def get_pit_stops_per_race(
    limit: int = 24,
    session_key: int | None = None,
    driver_number: int | None = None,
    team_name: str | None = None,
    *,
    engine: Optional[Engine] = None,
) -> pd.DataFrame:
    """Rank Grand Prix races by pit-stop counts with optional filters."""
    safe_limit = _validate_limit(limit)
    query = """
        SELECT
            session_key,
            round_number,
            meeting_name,
            country_name,
            year,
            race_start,
            COUNT(*) AS total_pit_records,
            COUNT(*) FILTER (WHERE stop_duration_seconds IS NOT NULL) AS measured_stationary_stops
        FROM v_pit_stops_analytics
        WHERE (CAST(:session_key AS BIGINT) IS NULL OR session_key = CAST(:session_key AS BIGINT))
          AND (CAST(:driver_number AS INTEGER) IS NULL OR driver_number = CAST(:driver_number AS INTEGER))
          AND (CAST(:team_name AS TEXT) IS NULL OR team_name = CAST(:team_name AS TEXT))
        GROUP BY session_key, round_number, meeting_name, country_name, year, race_start
        ORDER BY total_pit_records DESC, measured_stationary_stops DESC, meeting_name ASC
        LIMIT :limit;
    """
    return _run_query(
        query,
        {
            "limit": safe_limit,
            "session_key": session_key,
            "driver_number": driver_number,
            "team_name": team_name,
        },
        engine=engine,
    )
