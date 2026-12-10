"""Formatting, colour-mapping, and safe error/empty-state helpers for ApexLine UI."""

from __future__ import annotations

import html
from io import BytesIO
import re
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd
from PIL import Image, UnidentifiedImageError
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


def _format_display_dataframe(df: pd.DataFrame, column_map: dict[str, str]) -> pd.DataFrame:
    """Select and rename columns cleanly while preserving row order and underlying values."""
    if df.empty:
        return pd.DataFrame(columns=list(column_map.values()))
    available = [col for col in column_map if col in df.columns]
    return df[available].rename(columns={col: column_map[col] for col in available})


def format_fastest_stops_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format Pit Wall fastest stationary pit-stop rows with readable headings and units."""
    return _format_display_dataframe(
        df,
        {
            "Rank": "Rank",
            "meeting_name": "Grand Prix",
            "driver_name": "Driver",
            "team_name": "Team",
            "lap_number": "Lap",
            "stop_duration_seconds": "Stationary Stop (s)",
            "lane_duration_seconds": "Pit Lane (s)",
        },
    )


def format_longest_stints_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format Pit Wall longest valid tyre stints with readable headings and units."""
    return _format_display_dataframe(
        df,
        {
            "Rank": "Rank",
            "meeting_name": "Grand Prix",
            "driver_name": "Driver",
            "team_name": "Team",
            "compound": "Compound",
            "stint_number": "Stint #",
            "lap_start": "Start Lap",
            "lap_end": "End Lap",
            "stint_laps": "Valid Laps",
            "tyre_age_at_start": "Start Tyre Age (Laps)",
        },
    )


def format_pit_stops_by_race_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format Pit Wall race pit-stop counts with clear record vs. stationary labels."""
    return _format_display_dataframe(
        df,
        {
            "round_number": "Round",
            "meeting_name": "Grand Prix",
            "country_name": "Country",
            "total_pit_records": "Pit-Lane Records",
            "measured_stationary_stops": "Stationary Stops",
        },
    )


def format_strategy_comparison_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format Q21 observational stop-count strategy table for display."""
    return _format_display_dataframe(
        df,
        {
            "strategy_group": "Strategy Group",
            "total_entries": "Entries",
            "classified_count": "Classified Finishes",
            "dnf_count": "DNFs",
            "avg_classified_position": "Avg Classified Pos",
        },
    )


def format_weather_condition_pit_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format Q25 wet vs. dry pit-stop summary with explicit race sample size header."""
    return _format_display_dataframe(
        df,
        {
            "race_condition": "Condition",
            "race_sample_size": "Races (n)",
            "total_pit_records": "Pit-Lane Records",
            "avg_pit_records_per_race": "Avg Records / Race",
            "total_stationary_stops": "Stationary Stops",
            "avg_stationary_stops_per_race": "Avg Stationary / Race",
        },
    )


def format_temp_band_pit_table(df: pd.DataFrame) -> pd.DataFrame:
    """Format Q26 track temperature band pit summary, omitting internal band_order."""
    return _format_display_dataframe(
        df,
        {
            "track_temperature_band": "Track Temp Band",
            "race_count": "Races (n)",
            "total_pit_records": "Pit-Lane Records",
            "avg_pit_records_per_race": "Avg Records / Race",
            "total_stationary_stops": "Stationary Stops",
            "avg_stationary_stops_per_race": "Avg Stationary / Race",
        },
    )


def load_driver_headshot_bytes(url: Any, timeout: float = 2.5) -> bytes | None:
    """Download and validate a driver headshot image with a bounded timeout."""
    if url is None or pd.isna(url):
        return None
    cleaned = str(url).strip()
    parsed = urllib.parse.urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    try:
        req = urllib.request.Request(cleaned, headers={"User-Agent": "ApexLine/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            status = getattr(response, "status", 200)
            if status != 200:
                return None
            content_type = response.headers.get("Content-Type", "").lower() if response.headers else ""
            if content_type and not content_type.startswith("image/"):
                return None
            data = response.read()
        if not data:
            return None
        with Image.open(BytesIO(data)) as img:
            img.verify()
        return data
    except (urllib.error.URLError, TimeoutError, UnidentifiedImageError, OSError, ValueError):
        return None


@st.cache_data(ttl=3600, show_spinner=False)
def get_cached_driver_headshot_bytes(url: str) -> bytes | None:
    """Cache driver headshot retrieval across Streamlit reruns to avoid repeated network fetches."""
    return load_driver_headshot_bytes(url, timeout=2.5)


def build_driver_avatar_svg(full_name: str, acronym: Any, driver_number: int) -> str:
    """Build a crisp self-contained SVG badge used when driver headshots are unavailable."""
    raw_code = str(acronym).strip() if acronym is not None and not pd.isna(acronym) else ""
    badge_code = raw_code or "".join(part[0] for part in str(full_name).split()[:2]).upper() or "F1"
    safe_code = html.escape(badge_code[:4])
    safe_num = html.escape(f"#{int(driver_number)}")
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="130" height="130" viewBox="0 0 130 130" '
        'role="img" aria-label="Driver badge">'
        '<rect width="130" height="130" rx="14" fill="#111827"/>'
        '<rect width="130" height="8" rx="4" fill="#E10600"/>'
        f'<text x="65" y="64" text-anchor="middle" fill="#F9FAFB" font-family="sans-serif" '
        f'font-size="30" font-weight="700">{safe_code}</text>'
        f'<text x="65" y="96" text-anchor="middle" fill="#D1D5DB" font-family="monospace" '
        f'font-size="18" font-weight="600">{safe_num}</text>'
        "</svg>"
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
