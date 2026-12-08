"""Formatting, colour-mapping, and safe error/empty-state helpers for ApexLine UI."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd
import streamlit as st


COMPOUND_COLORS: dict[str, str] = {
    "SOFT": "#E80020",
    "MEDIUM": "#F5C518",
    "HARD": "#D1D5DB",
    "INTERMEDIATE": "#39B54A",
    "WET": "#0072CE",
    "UNKNOWN": "#6B7280",
}

COMPOUND_ORDER: tuple[str, ...] = ("SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET", "UNKNOWN")
_HEX_RE = re.compile(r"^[0-9A-Fa-f]{6}$")


def normalize_hex_color(value: Any, fallback: str = "#6B7280") -> str:
    """Return a valid #RRGGBB hex colour string or fallback."""
    if value is None or pd.isna(value):
        return fallback
    cleaned = str(value).strip().lstrip("#")
    if _HEX_RE.match(cleaned):
        return f"#{cleaned.upper()}"
    return fallback


def build_team_color_map(df: pd.DataFrame) -> dict[str, str]:
    """Build a Plotly color_discrete_map from team_name and team_colour columns."""
    if df.empty or not {"team_name", "team_colour"}.issubset(df.columns):
        return {}
    pairs = df[["team_name", "team_colour"]].dropna(subset=["team_name"]).drop_duplicates(subset=["team_name"])
    return {
        str(row["team_name"]): normalize_hex_color(row["team_colour"])
        for _, row in pairs.iterrows()
    }


def format_decimal(value: Any, decimals: int = 2, suffix: str = "", missing: str = "N/A") -> str:
    """Format a scalar numeric value safely, handling None and NaN."""
    if value is None or pd.isna(value):
        return missing
    return f"{float(value):.{decimals}f}{suffix}"


def classify_result_status(row: pd.Series) -> str:
    """Produce a clear human-readable race status badge from position and flags."""
    if bool(row.get("dsq", False)):
        return "DSQ"
    if bool(row.get("dns", False)):
        return "DNS"
    if bool(row.get("dnf", False)):
        return "DNF"
    pos = row.get("position")
    if pos is None or pd.isna(pos):
        return "NC"
    return f"P{int(pos)}"


def format_classification_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format race classification records for clean UI display."""
    if df.empty:
        return pd.DataFrame(columns=["Pos", "Driver", "No.", "Team", "Laps", "Gap", "Points"])
    out = df.copy()
    out["Pos"] = out.apply(classify_result_status, axis=1)
    display_cols = {
        "Pos": out["Pos"],
        "Driver": out["driver_name"],
        "No.": out["driver_number"],
        "Team": out["team_name"],
        "Laps": out["number_of_laps"],
        "Gap": out["gap_to_leader_raw"].fillna("—"),
        "Points": out["points"].fillna(0.0),
    }
    return pd.DataFrame(display_cols)


def format_pit_stops_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format race pit-stop records keeping stationary vs pit-lane durations clear."""
    if df.empty:
        return pd.DataFrame(columns=["Lap", "Driver", "Team", "Stationary Stop (s)", "Pit Lane (s)"])
    return pd.DataFrame(
        {
            "Lap": df["lap_number"],
            "Driver": df["driver_name"],
            "Team": df["team_name"],
            "Stationary Stop (s)": df["stop_duration_seconds"].map(lambda v: format_decimal(v, 3, missing="—")),
            "Pit Lane (s)": df["lane_duration_seconds"].map(lambda v: format_decimal(v, 3, missing="—")),
        }
    )


def render_friendly_db_error(area: str) -> None:
    """Display a sanitized database error message without leaking credentials or stack traces."""
    st.error(
        f"Unable to load {area} from PostgreSQL. "
        "Verify that the `apexline-postgres` container is running and `.env` is configured."
    )


def render_methodology_footer() -> None:
    """Render consistent data provenance and observational methodology notes."""
    st.divider()
    st.caption(
        "**ApexLine Data & Methodology:** Historical 2025 Formula 1 Grand Prix season data sourced from the "
        "unofficial OpenF1 API and served from PostgreSQL 16 (Sprint sessions excluded from GP race classifications). "
        "Stationary box time (`stop_duration_seconds`) is reported separately from pit-lane transit "
        "(`lane_duration_seconds`). Strategy and weather comparisons are observational, not causal."
    )
