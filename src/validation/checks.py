"""Data integrity, referential, uniqueness, and reconciliation validation checks."""

from __future__ import annotations

from typing import Any, Optional

import pandas as pd

from src.transformation.pipeline import TransformResult


class DataValidationError(ValueError):
    """Raised when curated DataFrames violate schema or integrity contracts."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__("Data validation failed:\n- " + "\n- ".join(errors))


def _check_unique(df: pd.DataFrame, cols: list[str], name: str, errors: list[str]) -> None:
    if df.empty:
        return
    if df[cols].isna().any().any():
        errors.append(f"{name}: key columns {cols} contain NULLs")
        return
    dup_count = int(df.duplicated(subset=cols).sum())
    if dup_count > 0:
        errors.append(f"{name}: found {dup_count} duplicate rows on key {cols}")


def validate_transformed_dataset(
    result: TransformResult,
    *,
    reconciliation_report: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Verify uniqueness, referential integrity, domain bounds, and P1 reconciliation."""
    errors: list[str] = []
    warnings: list[str] = []

    if result.meetings.empty:
        errors.append("meetings DataFrame is empty")
    if result.sessions.empty:
        errors.append("sessions DataFrame is empty")

    # 1. Natural / primary key uniqueness
    _check_unique(result.meetings, ["meeting_key"], "meetings", errors)
    _check_unique(result.sessions, ["session_key"], "sessions", errors)
    _check_unique(result.drivers, ["driver_number"], "drivers", errors)
    _check_unique(result.teams, ["team_name"], "teams", errors)
    _check_unique(result.session_driver_entries, ["session_key", "driver_number"], "session_driver_entries", errors)
    _check_unique(result.race_results, ["session_key", "driver_number"], "race_results", errors)
    _check_unique(result.pit_stops, ["session_key", "driver_number", "lap_number", "date_utc"], "pit_stops", errors)
    _check_unique(result.tyre_stints, ["session_key", "driver_number", "stint_number"], "tyre_stints", errors)
    _check_unique(result.race_weather_summary, ["session_key"], "race_weather_summary", errors)

    # 2. Pre-load referential integrity
    meeting_keys = set(result.meetings["meeting_key"]) if not result.meetings.empty else set()
    session_keys = set(result.sessions["session_key"]) if not result.sessions.empty else set()
    driver_nums = set(result.drivers["driver_number"]) if not result.drivers.empty else set()
    team_names = set(result.teams["team_name"]) if not result.teams.empty else set()

    if not result.sessions.empty:
        orphan_s = set(result.sessions["meeting_key"]) - meeting_keys
        if orphan_s:
            errors.append(f"sessions: orphan meeting_keys {sorted(orphan_s)}")

    if not result.session_driver_entries.empty:
        orphan_es = set(result.session_driver_entries["session_key"]) - session_keys
        orphan_ed = set(result.session_driver_entries["driver_number"]) - driver_nums
        orphan_et = set(result.session_driver_entries["team_name"]) - team_names
        if orphan_es:
            errors.append(f"session_driver_entries: orphan session_keys {sorted(orphan_es)}")
        if orphan_ed:
            errors.append(f"session_driver_entries: orphan driver_numbers {sorted(orphan_ed)}")
        if orphan_et:
            errors.append(f"session_driver_entries: orphan team_names {sorted(orphan_et)}")

    entry_keys = (
        set(zip(result.session_driver_entries["session_key"], result.session_driver_entries["driver_number"]))
        if not result.session_driver_entries.empty
        else set()
    )
    for table_name, df in (
        ("race_results", result.race_results),
        ("pit_stops", result.pit_stops),
        ("tyre_stints", result.tyre_stints),
    ):
        if not df.empty:
            child_keys = set(zip(df["session_key"], df["driver_number"]))
            orphans = child_keys - entry_keys
            if orphans:
                errors.append(f"{table_name}: {len(orphans)} orphan (session_key, driver_number) references")

    if not result.race_weather_summary.empty:
        orphan_w = set(result.race_weather_summary["session_key"]) - session_keys
        if orphan_w:
            errors.append(f"race_weather_summary: orphan session_keys {sorted(orphan_w)}")

    # 3. Ensure only Grand Prix Race sessions (never Sprint/Practice/Qualifying/Testing) appear in race fact tables
    if not result.sessions.empty and not result.meetings.empty:
        gp_meeting_keys = set(
            result.meetings.loc[(~result.meetings["is_testing"]) & (~result.meetings["is_cancelled"]), "meeting_key"]
        )
        race_session_keys = set(
            result.sessions.loc[
                (result.sessions["session_name"] == "Race")
                & (result.sessions["session_type"] == "Race")
                & (~result.sessions["is_cancelled"])
                & (result.sessions["meeting_key"].isin(gp_meeting_keys)),
                "session_key",
            ]
        )
        for table_name, df in (
            ("session_driver_entries", result.session_driver_entries),
            ("race_results", result.race_results),
            ("pit_stops", result.pit_stops),
            ("tyre_stints", result.tyre_stints),
            ("race_weather_summary", result.race_weather_summary),
        ):
            if not df.empty:
                non_gp = set(df["session_key"]) - race_session_keys
                if non_gp:
                    errors.append(f"{table_name}: contains non-GP-Race session_keys {sorted(non_gp)}")

    # 4. Domain bounds checks
    if not result.race_results.empty:
        pos = result.race_results["position"].dropna()
        if (pos < 1).any():
            errors.append("race_results: position < 1 found")

    if not result.pit_stops.empty:
        for col in ("lane_duration_seconds", "stop_duration_seconds"):
            vals = result.pit_stops[col].dropna()
            if (vals < 0).any():
                errors.append(f"pit_stops: negative values in {col}")

    if not result.race_weather_summary.empty:
        if (result.race_weather_summary["observation_count"] < 1).any():
            errors.append("race_weather_summary: observation_count < 1 found")

    if result.rejected_records:
        warnings.append(f"rejected_records={len(result.rejected_records)}")
    if result.anomalies:
        warnings.append(f"anomalies={len(result.anomalies)}")

    # 5. Cross-check against P1 reconciliation report
    reconciliation_diff: dict[str, Any] = {}
    if reconciliation_report is not None:
        expected_races = int(reconciliation_report.get("expected_race_sessions", 0))
        loaded_result_sessions = (
            int(result.race_results["session_key"].nunique()) if not result.race_results.empty else 0
        )
        if loaded_result_sessions != expected_races:
            errors.append(
                f"Race session count mismatch vs P1 report: race_results has {loaded_result_sessions}, expected {expected_races}"
            )
        reconciliation_diff = {
            "expected_race_sessions": expected_races,
            "curated_result_sessions": loaded_result_sessions,
            "curated_weather_sessions": int(result.race_weather_summary["session_key"].nunique())
            if not result.race_weather_summary.empty
            else 0,
            "curated_counts": result.row_counts(),
        }

    if errors:
        raise DataValidationError(errors)

    return {
        "status": "passed",
        "warnings": warnings,
        "reconciliation": reconciliation_diff,
    }
