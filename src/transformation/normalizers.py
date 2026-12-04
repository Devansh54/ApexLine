"""Null-safe scalar normalization helpers for OpenF1 payloads."""

from __future__ import annotations

import math
import re
from typing import Any, Optional


_HEX_COLOUR_RE = re.compile(r"^[0-9A-F]{6}$")


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def to_optional_int(value: Any, *, field_name: str = "value") -> Optional[int]:
    """Convert value to int or None without coercing missing values to zero."""
    if _is_missing(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"Expected integer for '{field_name}', got bool {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not value.is_integer():
            raise ValueError(f"Non-integer float for '{field_name}': {value!r}")
        return int(value)
    if isinstance(value, str):
        return int(value.strip())
    raise ValueError(f"Cannot convert '{field_name}' value {value!r} to int")


def to_optional_float(value: Any, *, field_name: str = "value") -> Optional[float]:
    """Convert value to finite float or None without coercing missing values to zero."""
    if _is_missing(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"Expected float for '{field_name}', got bool {value!r}")
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"Non-finite float for '{field_name}': {value!r}")
    return parsed


def to_bool(value: Any, *, field_name: str = "flag", default: Optional[bool] = None) -> bool:
    """Normalize OpenF1 boolean and 0/1 flags explicitly."""
    if _is_missing(value):
        if default is not None:
            return default
        raise ValueError(f"Missing required boolean '{field_name}'")
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(int(value))
    if isinstance(value, str):
        norm = value.strip().lower()
        if norm in {"true", "1", "yes"}:
            return True
        if norm in {"false", "0", "no"}:
            return False
    raise ValueError(f"Unsupported boolean encoding for '{field_name}': {value!r}")


def normalize_hex_colour(value: Any) -> Optional[str]:
    """Normalize a 6-character RGB hex team colour, returning None if missing/invalid."""
    if _is_missing(value):
        return None
    cleaned = str(value).strip().lstrip("#").upper()
    if _HEX_COLOUR_RE.match(cleaned):
        return cleaned
    return None


def parse_gap_to_leader(value: Any) -> tuple[Optional[str], Optional[float]]:
    """Preserve raw gap text (e.g. '+1 LAP') and parse numeric seconds when available."""
    if _is_missing(value):
        return None, None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        numeric = float(value)
        if not math.isfinite(numeric):
            return None, None
        raw = "0" if numeric == 0 else str(value)
        return raw, numeric

    raw_text = str(value).strip()
    candidate = raw_text.lstrip("+")
    try:
        numeric = float(candidate)
    except ValueError:
        return raw_text, None
    if not math.isfinite(numeric):
        return raw_text, None
    return raw_text, numeric


def compute_stint_length(lap_start: Optional[int], lap_end: Optional[int]) -> tuple[Optional[int], bool]:
    """Return (stint_length_laps, is_valid_lap_range); invalid or null bounds yield (None, False)."""
    if lap_start is None or lap_end is None:
        return None, False
    if lap_end < lap_start:
        return None, False
    return (lap_end - lap_start + 1), True
