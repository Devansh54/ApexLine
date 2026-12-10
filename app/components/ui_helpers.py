"""Formatting, colour-mapping, and safe error/empty-state helpers for ApexLine UI."""

from __future__ import annotations

import html
from io import BytesIO
import ipaddress
import re
import socket
from typing import Any
import urllib.error
import urllib.parse
import urllib.request
import warnings

import pandas as pd
from PIL import Image, UnidentifiedImageError
import streamlit as st


# Verified 2025 OpenF1 / F1 media dataset uses https://media.formula1.com exclusively (4.4–13.6 KiB PNGs).
ALLOWED_HEADSHOT_HOSTS: frozenset[str] = frozenset({"media.formula1.com"})
# 512 KiB provides ~38x headroom over the largest 2025 driver PNG (13.6 KiB) while blocking large downloads.
MAX_HEADSHOT_BYTES: int = 512 * 1024
MAX_HEADSHOT_WIDTH: int = 2048
MAX_HEADSHOT_HEIGHT: int = 2048
MAX_HEADSHOT_PIXELS: int = MAX_HEADSHOT_WIDTH * MAX_HEADSHOT_HEIGHT
MAX_HEADSHOT_REDIRECTS: int = 3
_HEADSHOT_CHUNK_BYTES: int = 16 * 1024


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


def _is_public_ip_address(ip_text: str) -> bool:
    """Return True only when ip_text is a globally routable IP address."""
    try:
        ip_obj = ipaddress.ip_address(ip_text.split("%", 1)[0])
    except ValueError:
        return False
    if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None:
        ip_obj = ip_obj.ipv4_mapped
    return (
        ip_obj.is_global
        and not ip_obj.is_private
        and not ip_obj.is_loopback
        and not ip_obj.is_link_local
        and not ip_obj.is_multicast
        and not ip_obj.is_reserved
        and not ip_obj.is_unspecified
    )


def _validate_headshot_url(raw_url: Any) -> tuple[str, str, int] | None:
    """Validate URL scheme, allowlisted host, credentials, and port before any network IO."""
    if raw_url is None or pd.isna(raw_url):
        return None
    cleaned = str(raw_url).strip()
    if not cleaned:
        return None
    try:
        parsed = urllib.parse.urlparse(cleaned)
    except ValueError:
        return None

    if parsed.scheme.lower() != "https" or not parsed.netloc:
        return None
    if parsed.username is not None or parsed.password is not None:
        return None
    try:
        port = parsed.port
    except ValueError:
        return None
    if port not in (None, 443):
        return None

    hostname = (parsed.hostname or "").lower().rstrip(".")
    if not hostname or hostname not in ALLOWED_HEADSHOT_HOSTS:
        return None
    try:
        ipaddress.ip_address(hostname)
        return None
    except ValueError:
        pass
    return cleaned, hostname, 443


def _verify_safe_resolved_ips(hostname: str, port: int = 443) -> bool:
    """Resolve hostname via DNS and ensure every address is globally routable (fail closed)."""
    try:
        addr_infos = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    except (socket.gaierror, OSError):
        return False
    if not addr_infos:
        return False
    ips = [info[4][0] for info in addr_infos if info and len(info) >= 5 and info[4]]
    return bool(ips) and all(_is_public_ip_address(ip) for ip in ips)


class _RestrictedRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Enforce bounded redirects strictly within ALLOWED_HEADSHOT_HOSTS and safe public IPs."""

    def __init__(self, max_redirects: int = MAX_HEADSHOT_REDIRECTS) -> None:
        self.max_redirects = max_redirects
        self.redirects_followed = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001, ANN201
        if code not in (301, 302, 303, 307, 308):
            raise urllib.error.HTTPError(req.full_url, code, msg, headers, fp)
        if self.redirects_followed >= self.max_redirects:
            raise urllib.error.HTTPError(req.full_url, code, "Too many image redirects", headers, fp)

        resolved_target = urllib.parse.urljoin(req.full_url, newurl)
        validated = _validate_headshot_url(resolved_target)
        if validated is None:
            raise urllib.error.HTTPError(req.full_url, code, "Blocked redirect to unapproved URL", headers, fp)
        clean_target, target_host, target_port = validated
        if not _verify_safe_resolved_ips(target_host, target_port):
            raise urllib.error.HTTPError(req.full_url, code, "Blocked redirect to unsafe address", headers, fp)

        self.redirects_followed += 1
        return super().redirect_request(req, fp, code, msg, headers, clean_target)


def _read_bounded_response(response: Any, max_bytes: int = MAX_HEADSHOT_BYTES) -> bytes | None:
    """Stream an HTTP response safely without downloading beyond max_bytes."""
    raw_len = response.headers.get("Content-Length") if getattr(response, "headers", None) else None
    if raw_len is not None:
        try:
            declared = int(str(raw_len).strip())
            if declared <= 0 or declared > max_bytes:
                return None
        except ValueError:
            return None

    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = response.read(_HEADSHOT_CHUNK_BYTES)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            return None
        chunks.append(chunk)
    return b"".join(chunks) if chunks else None


def _validate_image_bytes(data: bytes) -> bytes | None:
    """Verify image structure and safe dimensions before decoding pixel buffers."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as img_header:
                width, height = img_header.size
                if (
                    width <= 0
                    or height <= 0
                    or width > MAX_HEADSHOT_WIDTH
                    or height > MAX_HEADSHOT_HEIGHT
                    or (width * height) > MAX_HEADSHOT_PIXELS
                ):
                    return None
                img_header.verify()
            with Image.open(BytesIO(data)) as img_body:
                img_body.load()
        return data
    except (Image.DecompressionBombWarning, Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError):
        return None


def load_driver_headshot_bytes(
    url: Any,
    timeout: float = 2.5,
    *,
    max_bytes: int = MAX_HEADSHOT_BYTES,
    extra_handlers: tuple[urllib.request.BaseHandler, ...] = (),
) -> bytes | None:
    """Safely download and verify an allowlisted driver headshot image with bounded size and timeout."""
    validated = _validate_headshot_url(url)
    if validated is None:
        return None
    cleaned, hostname, port = validated
    if not _verify_safe_resolved_ips(hostname, port):
        return None

    opener = urllib.request.build_opener(*extra_handlers, _RestrictedRedirectHandler())
    try:
        req = urllib.request.Request(cleaned, headers={"User-Agent": "ApexLine/1.0"})
        with opener.open(req, timeout=timeout) as response:
            status = getattr(response, "status", 200)
            if status != 200:
                return None
            content_type = response.headers.get("Content-Type", "").lower().strip() if response.headers else ""
            if content_type and not content_type.startswith("image/"):
                return None
            data = _read_bounded_response(response, max_bytes=max_bytes)
        if not data:
            return None
        return _validate_image_bytes(data)
    except (urllib.error.URLError, TimeoutError, UnidentifiedImageError, OSError, ValueError):
        return None


@st.cache_data(ttl=3600, max_entries=64, show_spinner=False)
def get_cached_driver_headshot_bytes(url: str) -> bytes | None:
    """Cache verified headshots (and negative misses) across reruns to avoid repeated network IO."""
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
