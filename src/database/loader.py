"""Transactional, idempotent PostgreSQL loader for curated ApexLine datasets."""

from __future__ import annotations

from datetime import datetime, timezone
import math
from typing import Any

import pandas as pd
from sqlalchemy import Engine, text
from sqlalchemy.engine import Connection

from src.transformation.pipeline import TransformResult


TABLES_IN_LOAD_ORDER = (
    "meetings",
    "sessions",
    "drivers",
    "teams",
    "session_driver_entries",
    "race_results",
    "pit_stops",
    "tyre_stints",
    "race_weather_summary",
)


def _clean_scalar(value: Any) -> Any:
    """Convert Pandas NA/NaN/NaT/Timestamp types to native Python values or None."""
    if value is None:
        return None
    if value is pd.NA:
        return None
    if isinstance(value, pd.Timestamp):
        if pd.isna(value):
            return None
        return value.to_pydatetime()
    if isinstance(value, float) and math.isnan(value):
        return None
    if hasattr(value, "item") and not isinstance(value, (bytes, str)):
        return value.item()
    return value


def _df_to_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    if df.empty:
        return []
    records: list[dict[str, Any]] = []
    for raw in df.to_dict(orient="records"):
        records.append({k: _clean_scalar(v) for k, v in raw.items()})
    return records


def _upsert_batch(conn: Connection, sql: str, rows: list[dict[str, Any]]) -> int:
    if not rows:
        return 0
    conn.execute(text(sql), rows)
    return len(rows)


def _record_ingestion_run(
    conn: Connection,
    *,
    batch_id: str,
    entity_name: str,
    started_at: datetime,
    completed_at: datetime,
    status: str,
    row_count: int,
    rejected_count: int = 0,
    error_message: str | None = None,
) -> None:
    conn.execute(
        text(
            """
            INSERT INTO ingestion_runs (
                batch_id, stage, entity_name, session_key,
                started_at, completed_at, status, row_count, rejected_count, error_message
            ) VALUES (
                :batch_id, 'P2_LOAD', :entity_name, NULL,
                :started_at, :completed_at, :status, :row_count, :rejected_count, :error_message
            )
            """
        ),
        {
            "batch_id": batch_id,
            "entity_name": entity_name,
            "started_at": started_at,
            "completed_at": completed_at,
            "status": status,
            "row_count": row_count,
            "rejected_count": rejected_count,
            "error_message": error_message,
        },
    )


def fetch_table_counts(engine: Engine) -> dict[str, int]:
    """Query exact row counts for all core tables in PostgreSQL."""
    counts: dict[str, int] = {}
    with engine.connect() as conn:
        for table in TABLES_IN_LOAD_ORDER:
            counts[table] = int(conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one())
        counts["ingestion_runs"] = int(conn.execute(text("SELECT COUNT(*) FROM ingestion_runs")).scalar_one())
    return counts


def load_transformed_dataset(
    engine: Engine,
    result: TransformResult,
    *,
    batch_id: str,
) -> dict[str, int]:
    """Load all validated DataFrames into PostgreSQL in a single atomic transaction."""
    started_at = datetime.now(timezone.utc)

    with engine.begin() as conn:
        meetings_rows = _df_to_records(result.meetings)
        _upsert_batch(
            conn,
            """
            INSERT INTO meetings (
                meeting_key, meeting_name, meeting_official_name, country_name, country_code,
                location, circuit_key, circuit_short_name, circuit_type,
                date_start, date_end, year, is_cancelled, is_testing
            ) VALUES (
                :meeting_key, :meeting_name, :meeting_official_name, :country_name, :country_code,
                :location, :circuit_key, :circuit_short_name, :circuit_type,
                :date_start, :date_end, :year, :is_cancelled, :is_testing
            )
            ON CONFLICT (meeting_key) DO UPDATE SET
                meeting_name = EXCLUDED.meeting_name,
                meeting_official_name = EXCLUDED.meeting_official_name,
                country_name = EXCLUDED.country_name,
                country_code = EXCLUDED.country_code,
                location = EXCLUDED.location,
                circuit_key = EXCLUDED.circuit_key,
                circuit_short_name = EXCLUDED.circuit_short_name,
                circuit_type = EXCLUDED.circuit_type,
                date_start = EXCLUDED.date_start,
                date_end = EXCLUDED.date_end,
                year = EXCLUDED.year,
                is_cancelled = EXCLUDED.is_cancelled,
                is_testing = EXCLUDED.is_testing
            """,
            meetings_rows,
        )

        sessions_rows = _df_to_records(result.sessions)
        _upsert_batch(
            conn,
            """
            INSERT INTO sessions (
                session_key, meeting_key, session_name, session_type,
                date_start, date_end, is_cancelled
            ) VALUES (
                :session_key, :meeting_key, :session_name, :session_type,
                :date_start, :date_end, :is_cancelled
            )
            ON CONFLICT (session_key) DO UPDATE SET
                meeting_key = EXCLUDED.meeting_key,
                session_name = EXCLUDED.session_name,
                session_type = EXCLUDED.session_type,
                date_start = EXCLUDED.date_start,
                date_end = EXCLUDED.date_end,
                is_cancelled = EXCLUDED.is_cancelled
            """,
            sessions_rows,
        )

        drivers_rows = _df_to_records(result.drivers)
        _upsert_batch(
            conn,
            """
            INSERT INTO drivers (
                driver_number, full_name, first_name, last_name,
                name_acronym, broadcast_name, headshot_url
            ) VALUES (
                :driver_number, :full_name, :first_name, :last_name,
                :name_acronym, :broadcast_name, :headshot_url
            )
            ON CONFLICT (driver_number) DO UPDATE SET
                full_name = EXCLUDED.full_name,
                first_name = EXCLUDED.first_name,
                last_name = EXCLUDED.last_name,
                name_acronym = EXCLUDED.name_acronym,
                broadcast_name = EXCLUDED.broadcast_name,
                headshot_url = EXCLUDED.headshot_url
            """,
            drivers_rows,
        )

        teams_rows = _df_to_records(result.teams)
        _upsert_batch(
            conn,
            """
            INSERT INTO teams (team_name, default_colour)
            VALUES (:team_name, :default_colour)
            ON CONFLICT (team_name) DO UPDATE SET
                default_colour = COALESCE(EXCLUDED.default_colour, teams.default_colour)
            """,
            teams_rows,
        )

        team_map = {
            row[0]: int(row[1])
            for row in conn.execute(text("SELECT team_name, team_id FROM teams")).fetchall()
        }

        raw_entries = _df_to_records(result.session_driver_entries)
        entries_rows = [
            {
                "session_key": r["session_key"],
                "driver_number": r["driver_number"],
                "team_id": team_map[r["team_name"]],
                "team_colour_at_session": r["team_colour_at_session"],
            }
            for r in raw_entries
        ]
        _upsert_batch(
            conn,
            """
            INSERT INTO session_driver_entries (
                session_key, driver_number, team_id, team_colour_at_session
            ) VALUES (
                :session_key, :driver_number, :team_id, :team_colour_at_session
            )
            ON CONFLICT (session_key, driver_number) DO UPDATE SET
                team_id = EXCLUDED.team_id,
                team_colour_at_session = EXCLUDED.team_colour_at_session
            """,
            entries_rows,
        )

        results_rows = _df_to_records(result.race_results)
        _upsert_batch(
            conn,
            """
            INSERT INTO race_results (
                session_key, driver_number, position, number_of_laps, points,
                duration_seconds, gap_to_leader_raw, gap_to_leader_seconds,
                dnf, dns, dsq
            ) VALUES (
                :session_key, :driver_number, :position, :number_of_laps, :points,
                :duration_seconds, :gap_to_leader_raw, :gap_to_leader_seconds,
                :dnf, :dns, :dsq
            )
            ON CONFLICT (session_key, driver_number) DO UPDATE SET
                position = EXCLUDED.position,
                number_of_laps = EXCLUDED.number_of_laps,
                points = EXCLUDED.points,
                duration_seconds = EXCLUDED.duration_seconds,
                gap_to_leader_raw = EXCLUDED.gap_to_leader_raw,
                gap_to_leader_seconds = EXCLUDED.gap_to_leader_seconds,
                dnf = EXCLUDED.dnf,
                dns = EXCLUDED.dns,
                dsq = EXCLUDED.dsq
            """,
            results_rows,
        )

        pit_rows = _df_to_records(result.pit_stops)
        _upsert_batch(
            conn,
            """
            INSERT INTO pit_stops (
                session_key, driver_number, lap_number, date_utc,
                lane_duration_seconds, stop_duration_seconds
            ) VALUES (
                :session_key, :driver_number, :lap_number, :date_utc,
                :lane_duration_seconds, :stop_duration_seconds
            )
            ON CONFLICT (session_key, driver_number, lap_number, date_utc) DO UPDATE SET
                lane_duration_seconds = EXCLUDED.lane_duration_seconds,
                stop_duration_seconds = EXCLUDED.stop_duration_seconds
            """,
            pit_rows,
        )

        stints_rows = _df_to_records(result.tyre_stints)
        _upsert_batch(
            conn,
            """
            INSERT INTO tyre_stints (
                session_key, driver_number, stint_number, compound,
                lap_start, lap_end, tyre_age_at_start, is_valid_lap_range
            ) VALUES (
                :session_key, :driver_number, :stint_number, :compound,
                :lap_start, :lap_end, :tyre_age_at_start, :is_valid_lap_range
            )
            ON CONFLICT (session_key, driver_number, stint_number) DO UPDATE SET
                compound = EXCLUDED.compound,
                lap_start = EXCLUDED.lap_start,
                lap_end = EXCLUDED.lap_end,
                tyre_age_at_start = EXCLUDED.tyre_age_at_start,
                is_valid_lap_range = EXCLUDED.is_valid_lap_range
            """,
            stints_rows,
        )

        weather_rows = _df_to_records(result.race_weather_summary)
        _upsert_batch(
            conn,
            """
            INSERT INTO race_weather_summary (
                session_key, avg_air_temp, avg_track_temp, max_track_temp,
                avg_humidity, had_rain, observation_count,
                first_observation_utc, last_observation_utc
            ) VALUES (
                :session_key, :avg_air_temp, :avg_track_temp, :max_track_temp,
                :avg_humidity, :had_rain, :observation_count,
                :first_observation_utc, :last_observation_utc
            )
            ON CONFLICT (session_key) DO UPDATE SET
                avg_air_temp = EXCLUDED.avg_air_temp,
                avg_track_temp = EXCLUDED.avg_track_temp,
                max_track_temp = EXCLUDED.max_track_temp,
                avg_humidity = EXCLUDED.avg_humidity,
                had_rain = EXCLUDED.had_rain,
                observation_count = EXCLUDED.observation_count,
                first_observation_utc = EXCLUDED.first_observation_utc,
                last_observation_utc = EXCLUDED.last_observation_utc
            """,
            weather_rows,
        )

        completed_at = datetime.now(timezone.utc)
        for entity_name, count in result.row_counts().items():
            _record_ingestion_run(
                conn,
                batch_id=batch_id,
                entity_name=entity_name,
                started_at=started_at,
                completed_at=completed_at,
                status="success",
                row_count=count,
                rejected_count=0,
            )

    return fetch_table_counts(engine)
