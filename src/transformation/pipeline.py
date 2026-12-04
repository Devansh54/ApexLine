"""Pandas transformation pipeline converting raw OpenF1 JSON into relational DataFrames."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Optional

import pandas as pd

from src.ingestion.discovery import is_testing_meeting, parse_utc_timestamp
from src.ingestion.storage import RawSnapshotStore
from src.transformation.normalizers import (
    compute_stint_length,
    normalize_hex_colour,
    parse_gap_to_leader,
    to_bool,
    to_optional_float,
    to_optional_int,
)


@dataclass
class TransformResult:
    """Curated DataFrames and transformation audit artifacts ready for validation and DB load."""

    meetings: pd.DataFrame
    sessions: pd.DataFrame
    drivers: pd.DataFrame
    teams: pd.DataFrame
    session_driver_entries: pd.DataFrame
    race_results: pd.DataFrame
    pit_stops: pd.DataFrame
    tyre_stints: pd.DataFrame
    race_weather_summary: pd.DataFrame
    rejected_records: list[dict[str, Any]] = field(default_factory=list)
    anomalies: list[dict[str, Any]] = field(default_factory=list)

    def row_counts(self) -> dict[str, int]:
        return {
            "meetings": len(self.meetings),
            "sessions": len(self.sessions),
            "drivers": len(self.drivers),
            "teams": len(self.teams),
            "session_driver_entries": len(self.session_driver_entries),
            "race_results": len(self.race_results),
            "pit_stops": len(self.pit_stops),
            "tyre_stints": len(self.tyre_stints),
            "race_weather_summary": len(self.race_weather_summary),
        }


def _dedupe_records(
    rows: list[dict[str, Any]],
    *,
    key_columns: list[str],
    entity_name: str,
    anomalies: list[dict[str, Any]],
    keep: str = "last",
) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    dup_mask = df.duplicated(subset=key_columns, keep=keep)
    dup_count = int(dup_mask.sum())
    if dup_count > 0:
        anomalies.append(
            {
                "entity": entity_name,
                "type": "duplicate_natural_key",
                "count": dup_count,
                "key_columns": key_columns,
            }
        )
        df = df.drop_duplicates(subset=key_columns, keep=keep)
    return df.reset_index(drop=True)


def transform_meetings(
    raw_meetings: list[dict[str, Any]],
    *,
    target_year: int = 2025,
    rejected: Optional[list[dict[str, Any]]] = None,
    anomalies: Optional[list[dict[str, Any]]] = None,
) -> pd.DataFrame:
    """Normalize OpenF1 meetings payload into relational meetings DataFrame."""
    rej = rejected if rejected is not None else []
    anom = anomalies if anomalies is not None else []
    cleaned: list[dict[str, Any]] = []

    for idx, row in enumerate(raw_meetings):
        try:
            year = to_optional_int(row.get("year"), field_name="year")
            if year != target_year:
                continue
            meeting_key = to_optional_int(row.get("meeting_key"), field_name="meeting_key")
            if meeting_key is None:
                raise ValueError("Missing meeting_key")
            date_start = parse_utc_timestamp(row.get("date_start"), field_name="meetings.date_start")
            date_end_raw = row.get("date_end")
            date_end = parse_utc_timestamp(date_end_raw, field_name="meetings.date_end") if date_end_raw else None

            country_code = str(row.get("country_code") or "").strip().upper()
            if len(country_code) != 3:
                raise ValueError(f"Invalid country_code {country_code!r}")

            cleaned.append(
                {
                    "meeting_key": meeting_key,
                    "meeting_name": str(row["meeting_name"]).strip(),
                    "meeting_official_name": str(row["meeting_official_name"]).strip()
                    if row.get("meeting_official_name")
                    else None,
                    "country_name": str(row["country_name"]).strip(),
                    "country_code": country_code,
                    "location": str(row["location"]).strip(),
                    "circuit_key": to_optional_int(row.get("circuit_key"), field_name="circuit_key"),
                    "circuit_short_name": str(row["circuit_short_name"]).strip(),
                    "circuit_type": str(row["circuit_type"]).strip() if row.get("circuit_type") else None,
                    "date_start": date_start,
                    "date_end": date_end,
                    "year": year,
                    "is_cancelled": to_bool(row.get("is_cancelled"), field_name="is_cancelled", default=False),
                    "is_testing": is_testing_meeting(row),
                }
            )
        except Exception as exc:
            rej.append({"entity": "meetings", "index": idx, "reason": str(exc), "raw": row})

    df = _dedupe_records(cleaned, key_columns=["meeting_key"], entity_name="meetings", anomalies=anom)
    if not df.empty:
        df = df.sort_values(["date_start", "meeting_key"]).reset_index(drop=True)
    return df


def transform_sessions(
    raw_sessions: list[dict[str, Any]],
    *,
    valid_meeting_keys: set[int],
    target_year: int = 2025,
    rejected: Optional[list[dict[str, Any]]] = None,
    anomalies: Optional[list[dict[str, Any]]] = None,
) -> pd.DataFrame:
    """Normalize OpenF1 sessions payload into relational sessions DataFrame."""
    rej = rejected if rejected is not None else []
    anom = anomalies if anomalies is not None else []
    cleaned: list[dict[str, Any]] = []

    for idx, row in enumerate(raw_sessions):
        try:
            year = to_optional_int(row.get("year"), field_name="year")
            if year is not None and year != target_year:
                continue
            session_key = to_optional_int(row.get("session_key"), field_name="session_key")
            meeting_key = to_optional_int(row.get("meeting_key"), field_name="meeting_key")
            if session_key is None or meeting_key is None:
                raise ValueError("Missing session_key or meeting_key")
            if meeting_key not in valid_meeting_keys:
                raise ValueError(f"Orphan meeting_key={meeting_key}")

            date_start = parse_utc_timestamp(row.get("date_start"), field_name="sessions.date_start")
            date_end = parse_utc_timestamp(row.get("date_end"), field_name="sessions.date_end")

            cleaned.append(
                {
                    "session_key": session_key,
                    "meeting_key": meeting_key,
                    "session_name": str(row["session_name"]).strip(),
                    "session_type": str(row["session_type"]).strip(),
                    "date_start": date_start,
                    "date_end": date_end,
                    "is_cancelled": to_bool(row.get("is_cancelled"), field_name="is_cancelled", default=False),
                }
            )
        except Exception as exc:
            rej.append({"entity": "sessions", "index": idx, "reason": str(exc), "raw": row})

    df = _dedupe_records(cleaned, key_columns=["session_key"], entity_name="sessions", anomalies=anom)
    if not df.empty:
        df = df.sort_values(["date_start", "session_key"]).reset_index(drop=True)
    return df


def transform_drivers_and_entries(
    raw_drivers_by_session: dict[int, list[dict[str, Any]]],
    *,
    valid_race_session_keys: set[int],
    rejected: Optional[list[dict[str, Any]]] = None,
    anomalies: Optional[list[dict[str, Any]]] = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build drivers, teams, and session_driver_entries preserving mid-season team changes."""
    rej = rejected if rejected is not None else []
    anom = anomalies if anomalies is not None else []

    driver_rows: list[dict[str, Any]] = []
    team_rows: list[dict[str, Any]] = []
    entry_rows: list[dict[str, Any]] = []

    for sk in sorted(raw_drivers_by_session):
        if sk not in valid_race_session_keys:
            continue
        for idx, row in enumerate(raw_drivers_by_session[sk]):
            try:
                row_sk = to_optional_int(row.get("session_key"), field_name="session_key") or sk
                if row_sk != sk:
                    raise ValueError(f"Mismatched session_key {row_sk} != {sk}")
                driver_number = to_optional_int(row.get("driver_number"), field_name="driver_number")
                if driver_number is None:
                    raise ValueError("Missing driver_number")

                team_name = str(row.get("team_name") or "").strip()
                if not team_name:
                    raise ValueError("Missing team_name")
                team_colour = normalize_hex_colour(row.get("team_colour"))

                acronym = str(row.get("name_acronym") or "").strip().upper()
                if len(acronym) != 3:
                    raise ValueError(f"Invalid name_acronym {acronym!r}")

                driver_rows.append(
                    {
                        "driver_number": driver_number,
                        "full_name": str(row["full_name"]).strip(),
                        "first_name": str(row["first_name"]).strip(),
                        "last_name": str(row["last_name"]).strip(),
                        "name_acronym": acronym,
                        "broadcast_name": str(row["broadcast_name"]).strip() if row.get("broadcast_name") else None,
                        "headshot_url": str(row["headshot_url"]).strip() if row.get("headshot_url") else None,
                    }
                )
                team_rows.append(
                    {
                        "team_name": team_name,
                        "default_colour": team_colour,
                    }
                )
                entry_rows.append(
                    {
                        "session_key": sk,
                        "driver_number": driver_number,
                        "team_name": team_name,
                        "team_colour_at_session": team_colour,
                    }
                )
            except Exception as exc:
                rej.append({"entity": "drivers", "session_key": sk, "index": idx, "reason": str(exc), "raw": row})

    drivers_df = _dedupe_records(driver_rows, key_columns=["driver_number"], entity_name="drivers", anomalies=anom)
    teams_df = _dedupe_records(team_rows, key_columns=["team_name"], entity_name="teams", anomalies=anom)
    entries_df = _dedupe_records(
        entry_rows,
        key_columns=["session_key", "driver_number"],
        entity_name="session_driver_entries",
        anomalies=anom,
    )

    if not drivers_df.empty:
        drivers_df = drivers_df.sort_values("driver_number").reset_index(drop=True)
    if not teams_df.empty:
        teams_df = teams_df.sort_values("team_name").reset_index(drop=True)
    if not entries_df.empty:
        entries_df = entries_df.sort_values(["session_key", "driver_number"]).reset_index(drop=True)

    return drivers_df, teams_df, entries_df


def transform_race_results(
    raw_results_by_session: dict[int, list[dict[str, Any]]],
    *,
    valid_entry_keys: set[tuple[int, int]],
    rejected: Optional[list[dict[str, Any]]] = None,
    anomalies: Optional[list[dict[str, Any]]] = None,
) -> pd.DataFrame:
    """Normalize OpenF1 session_result payloads for Race sessions only."""
    rej = rejected if rejected is not None else []
    anom = anomalies if anomalies is not None else []
    cleaned: list[dict[str, Any]] = []

    for sk in sorted(raw_results_by_session):
        for idx, row in enumerate(raw_results_by_session[sk]):
            try:
                row_sk = to_optional_int(row.get("session_key"), field_name="session_key") or sk
                driver_number = to_optional_int(row.get("driver_number"), field_name="driver_number")
                if driver_number is None or (row_sk, driver_number) not in valid_entry_keys:
                    raise ValueError(f"Orphan session_driver_entry ({row_sk}, {driver_number})")

                gap_raw, gap_seconds = parse_gap_to_leader(row.get("gap_to_leader"))
                duration_raw = row.get("duration")
                duration_seconds = (
                    None
                    if isinstance(duration_raw, list)
                    else to_optional_float(duration_raw, field_name="duration")
                )

                cleaned.append(
                    {
                        "session_key": row_sk,
                        "driver_number": driver_number,
                        "position": to_optional_int(row.get("position"), field_name="position"),
                        "number_of_laps": to_optional_int(row.get("number_of_laps"), field_name="number_of_laps"),
                        "points": to_optional_float(row.get("points"), field_name="points"),
                        "duration_seconds": duration_seconds,
                        "gap_to_leader_raw": gap_raw,
                        "gap_to_leader_seconds": gap_seconds,
                        "dnf": to_bool(row.get("dnf"), field_name="dnf", default=False),
                        "dns": to_bool(row.get("dns"), field_name="dns", default=False),
                        "dsq": to_bool(row.get("dsq"), field_name="dsq", default=False),
                    }
                )
            except Exception as exc:
                rej.append(
                    {"entity": "race_results", "session_key": sk, "index": idx, "reason": str(exc), "raw": row}
                )

    df = _dedupe_records(
        cleaned,
        key_columns=["session_key", "driver_number"],
        entity_name="race_results",
        anomalies=anom,
    )
    return df


def transform_pit_stops(
    raw_pits_by_session: dict[int, list[dict[str, Any]]],
    *,
    valid_entry_keys: set[tuple[int, int]],
    rejected: Optional[list[dict[str, Any]]] = None,
    anomalies: Optional[list[dict[str, Any]]] = None,
) -> pd.DataFrame:
    """Normalize OpenF1 pit records keeping lane_duration and stationary stop_duration separate."""
    rej = rejected if rejected is not None else []
    anom = anomalies if anomalies is not None else []
    cleaned: list[dict[str, Any]] = []

    for sk in sorted(raw_pits_by_session):
        for idx, row in enumerate(raw_pits_by_session[sk]):
            try:
                row_sk = to_optional_int(row.get("session_key"), field_name="session_key") or sk
                driver_number = to_optional_int(row.get("driver_number"), field_name="driver_number")
                if driver_number is None or (row_sk, driver_number) not in valid_entry_keys:
                    raise ValueError(f"Orphan session_driver_entry ({row_sk}, {driver_number})")

                lap_number = to_optional_int(row.get("lap_number"), field_name="lap_number")
                if lap_number is None:
                    raise ValueError("Missing lap_number")
                date_utc = parse_utc_timestamp(row.get("date"), field_name="pit.date")

                # Prefer non-deprecated lane_duration; fall back to pit_duration only if absent
                lane_val = row.get("lane_duration")
                if lane_val is None and "pit_duration" in row:
                    lane_val = row.get("pit_duration")

                cleaned.append(
                    {
                        "session_key": row_sk,
                        "driver_number": driver_number,
                        "lap_number": lap_number,
                        "date_utc": date_utc,
                        "lane_duration_seconds": to_optional_float(lane_val, field_name="lane_duration"),
                        "stop_duration_seconds": to_optional_float(
                            row.get("stop_duration"), field_name="stop_duration"
                        ),
                    }
                )
            except Exception as exc:
                rej.append({"entity": "pit_stops", "session_key": sk, "index": idx, "reason": str(exc), "raw": row})

    df = _dedupe_records(
        cleaned,
        key_columns=["session_key", "driver_number", "lap_number", "date_utc"],
        entity_name="pit_stops",
        anomalies=anom,
    )
    return df


def transform_tyre_stints(
    raw_stints_by_session: dict[int, list[dict[str, Any]]],
    *,
    valid_entry_keys: set[tuple[int, int]],
    rejected: Optional[list[dict[str, Any]]] = None,
    anomalies: Optional[list[dict[str, Any]]] = None,
) -> pd.DataFrame:
    """Normalize OpenF1 stints payloads and flag invalid/null lap ranges without coercion."""
    rej = rejected if rejected is not None else []
    anom = anomalies if anomalies is not None else []
    cleaned: list[dict[str, Any]] = []

    for sk in sorted(raw_stints_by_session):
        for idx, row in enumerate(raw_stints_by_session[sk]):
            try:
                row_sk = to_optional_int(row.get("session_key"), field_name="session_key") or sk
                driver_number = to_optional_int(row.get("driver_number"), field_name="driver_number")
                if driver_number is None or (row_sk, driver_number) not in valid_entry_keys:
                    raise ValueError(f"Orphan session_driver_entry ({row_sk}, {driver_number})")

                stint_number = to_optional_int(row.get("stint_number"), field_name="stint_number")
                if stint_number is None:
                    raise ValueError("Missing stint_number")

                lap_start = to_optional_int(row.get("lap_start"), field_name="lap_start")
                lap_end = to_optional_int(row.get("lap_end"), field_name="lap_end")
                _, is_valid_range = compute_stint_length(lap_start, lap_end)
                if not is_valid_range:
                    anom.append(
                        {
                            "entity": "tyre_stints",
                            "type": "invalid_or_null_lap_range",
                            "session_key": row_sk,
                            "driver_number": driver_number,
                            "stint_number": stint_number,
                            "lap_start": lap_start,
                            "lap_end": lap_end,
                        }
                    )

                compound_raw = row.get("compound")
                compound = str(compound_raw).strip().upper() if compound_raw else None

                cleaned.append(
                    {
                        "session_key": row_sk,
                        "driver_number": driver_number,
                        "stint_number": stint_number,
                        "compound": compound,
                        "lap_start": lap_start,
                        "lap_end": lap_end,
                        "tyre_age_at_start": to_optional_int(
                            row.get("tyre_age_at_start"), field_name="tyre_age_at_start"
                        ),
                        "is_valid_lap_range": is_valid_range,
                    }
                )
            except Exception as exc:
                rej.append(
                    {"entity": "tyre_stints", "session_key": sk, "index": idx, "reason": str(exc), "raw": row}
                )

    df = _dedupe_records(
        cleaned,
        key_columns=["session_key", "driver_number", "stint_number"],
        entity_name="tyre_stints",
        anomalies=anom,
    )
    return df


def transform_weather_summaries(
    raw_weather_by_session: dict[int, list[dict[str, Any]]],
    *,
    valid_race_session_keys: set[int],
    rejected: Optional[list[dict[str, Any]]] = None,
    anomalies: Optional[list[dict[str, Any]]] = None,
) -> pd.DataFrame:
    """Aggregate minute-level weather readings with Pandas into one summary row per race."""
    rej = rejected if rejected is not None else []
    anom = anomalies if anomalies is not None else []
    summaries: list[dict[str, Any]] = []

    for sk in sorted(raw_weather_by_session):
        if sk not in valid_race_session_keys:
            continue
        obs = raw_weather_by_session[sk]
        if not obs:
            anom.append({"entity": "race_weather_summary", "type": "no_observations", "session_key": sk})
            continue

        valid_rows: list[dict[str, Any]] = []
        for idx, row in enumerate(obs):
            try:
                dt = parse_utc_timestamp(row.get("date"), field_name="weather.date")
                air = to_optional_float(row.get("air_temperature"), field_name="air_temperature")
                track = to_optional_float(row.get("track_temperature"), field_name="track_temperature")
                hum = to_optional_float(row.get("humidity"), field_name="humidity")
                rain = to_bool(row.get("rainfall"), field_name="rainfall", default=False)
                if air is None or track is None or hum is None:
                    raise ValueError("Missing numeric weather metric")
                valid_rows.append(
                    {
                        "date_utc": dt,
                        "air_temperature": air,
                        "track_temperature": track,
                        "humidity": hum,
                        "rainfall": rain,
                    }
                )
            except Exception as exc:
                rej.append(
                    {"entity": "weather", "session_key": sk, "index": idx, "reason": str(exc), "raw": row}
                )

        if not valid_rows:
            anom.append({"entity": "race_weather_summary", "type": "all_observations_invalid", "session_key": sk})
            continue

        obs_df = pd.DataFrame(valid_rows)
        summaries.append(
            {
                "session_key": sk,
                "avg_air_temp": round(float(obs_df["air_temperature"].mean()), 2),
                "avg_track_temp": round(float(obs_df["track_temperature"].mean()), 2),
                "max_track_temp": round(float(obs_df["track_temperature"].max()), 2),
                "avg_humidity": round(float(obs_df["humidity"].mean()), 2),
                "had_rain": bool(obs_df["rainfall"].any()),
                "observation_count": int(len(obs_df)),
                "first_observation_utc": obs_df["date_utc"].min().to_pydatetime(),
                "last_observation_utc": obs_df["date_utc"].max().to_pydatetime(),
            }
        )

    return pd.DataFrame(summaries)


def transform_raw_season(store: RawSnapshotStore, *, target_year: int = 2025) -> TransformResult:
    """Load persisted P1 raw JSON snapshots and transform the full season into DataFrames."""
    rejected: list[dict[str, Any]] = []
    anomalies: list[dict[str, Any]] = []

    raw_meetings = store.read_json(store.meetings_path())
    raw_sessions = store.read_json(store.sessions_path())
    manifest = store.read_json(store.manifest_path())

    meetings_df = transform_meetings(raw_meetings, target_year=target_year, rejected=rejected, anomalies=anomalies)
    valid_meeting_keys = set(meetings_df["meeting_key"].tolist()) if not meetings_df.empty else set()

    sessions_df = transform_sessions(
        raw_sessions,
        valid_meeting_keys=valid_meeting_keys,
        target_year=target_year,
        rejected=rejected,
        anomalies=anomalies,
    )

    eligible_race_keys = {int(item["session_key"]) for item in manifest["eligible_race_sessions"]}

    raw_drivers: dict[int, list[dict[str, Any]]] = {}
    raw_results: dict[int, list[dict[str, Any]]] = {}
    raw_pits: dict[int, list[dict[str, Any]]] = {}
    raw_stints: dict[int, list[dict[str, Any]]] = {}
    raw_weather: dict[int, list[dict[str, Any]]] = {}

    for sk in sorted(eligible_race_keys):
        raw_drivers[sk] = store.read_json(store.session_endpoint_path(sk, "drivers"))
        raw_results[sk] = store.read_json(store.session_endpoint_path(sk, "session_result"))
        raw_pits[sk] = store.read_json(store.session_endpoint_path(sk, "pit"))
        raw_stints[sk] = store.read_json(store.session_endpoint_path(sk, "stints"))
        raw_weather[sk] = store.read_json(store.session_endpoint_path(sk, "weather"))

    drivers_df, teams_df, entries_df = transform_drivers_and_entries(
        raw_drivers,
        valid_race_session_keys=eligible_race_keys,
        rejected=rejected,
        anomalies=anomalies,
    )

    valid_entry_keys: set[tuple[int, int]] = set(
        zip(entries_df["session_key"].tolist(), entries_df["driver_number"].tolist())
    ) if not entries_df.empty else set()

    results_df = transform_race_results(
        raw_results, valid_entry_keys=valid_entry_keys, rejected=rejected, anomalies=anomalies
    )
    pits_df = transform_pit_stops(
        raw_pits, valid_entry_keys=valid_entry_keys, rejected=rejected, anomalies=anomalies
    )
    stints_df = transform_tyre_stints(
        raw_stints, valid_entry_keys=valid_entry_keys, rejected=rejected, anomalies=anomalies
    )
    weather_df = transform_weather_summaries(
        raw_weather, valid_race_session_keys=eligible_race_keys, rejected=rejected, anomalies=anomalies
    )

    return TransformResult(
        meetings=meetings_df,
        sessions=sessions_df,
        drivers=drivers_df,
        teams=teams_df,
        session_driver_entries=entries_df,
        race_results=results_df,
        pit_stops=pits_df,
        tyre_stints=stints_df,
        race_weather_summary=weather_df,
        rejected_records=rejected,
        anomalies=anomalies,
    )
