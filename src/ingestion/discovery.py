"""Meeting and session discovery, validation, and manifest construction."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from src.ingestion.client import PayloadValidationError


REQUIRED_MEETING_KEYS = frozenset({"meeting_key", "meeting_name", "date_start", "year"})
REQUIRED_SESSION_KEYS = frozenset(
    {"session_key", "meeting_key", "session_name", "session_type", "date_start", "date_end"}
)
RACE_ENDPOINTS = ("drivers", "session_result", "pit", "stints", "weather")


def parse_utc_timestamp(value: Any, *, field_name: str = "date") -> datetime:
    """Parse an ISO-8601 timestamp string into a timezone-aware UTC datetime."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Timestamp field '{field_name}' must be a non-empty ISO-8601 string, got {value!r}")
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _validate_required_keys(
    records: list[dict[str, Any]],
    required_keys: frozenset[str],
    endpoint: str,
) -> None:
    for idx, row in enumerate(records):
        missing = sorted(key for key in required_keys if key not in row or row[key] is None)
        if missing:
            raise PayloadValidationError(
                f"Missing required keys {missing} at {endpoint}[{idx}]",
                endpoint=endpoint,
            )


def is_testing_meeting(meeting: dict[str, Any]) -> bool:
    """Return True if a meeting represents pre-season or in-season testing."""
    name = str(meeting.get("meeting_name") or "")
    official = str(meeting.get("meeting_official_name") or "")
    return "testing" in name.lower() or "testing" in official.lower()


def build_session_manifest(
    meetings: list[dict[str, Any]],
    sessions: list[dict[str, Any]],
    *,
    target_year: int = 2025,
) -> dict[str, Any]:
    """Classify 2025 meetings/sessions and build a deterministic Race extraction manifest."""
    _validate_required_keys(meetings, REQUIRED_MEETING_KEYS, "meetings")
    _validate_required_keys(sessions, REQUIRED_SESSION_KEYS, "sessions")

    meetings_by_key: dict[int, dict[str, Any]] = {}
    meeting_catalog: list[dict[str, Any]] = []
    testing_meeting_count = 0
    cancelled_meeting_count = 0

    for m in meetings:
        meeting_key = int(m["meeting_key"])
        testing = is_testing_meeting(m)
        cancelled = bool(m.get("is_cancelled", False))
        year = int(m["year"])
        start_utc = parse_utc_timestamp(m["date_start"], field_name="meetings.date_start")

        if testing:
            testing_meeting_count += 1
        if cancelled:
            cancelled_meeting_count += 1

        entry = {
            "meeting_key": meeting_key,
            "meeting_name": m["meeting_name"],
            "country_name": m.get("country_name"),
            "circuit_short_name": m.get("circuit_short_name"),
            "circuit_type": m.get("circuit_type"),
            "date_start_utc": start_utc.isoformat(),
            "year": year,
            "is_testing": testing,
            "is_cancelled": cancelled,
        }
        meetings_by_key[meeting_key] = entry
        meeting_catalog.append(entry)

    meeting_catalog.sort(key=lambda item: (item["date_start_utc"], item["meeting_key"]))

    eligible_races: list[dict[str, Any]] = []
    excluded_sessions: list[dict[str, Any]] = []
    sprint_count = 0
    cancelled_session_count = 0

    for s in sessions:
        session_key = int(s["session_key"])
        meeting_key = int(s["meeting_key"])
        session_name = str(s["session_name"]).strip()
        session_type = str(s["session_type"]).strip()
        session_year = int(s.get("year") if s.get("year") is not None else target_year)
        session_cancelled = bool(s.get("is_cancelled", False))
        start_utc = parse_utc_timestamp(s["date_start"], field_name="sessions.date_start")
        end_utc = parse_utc_timestamp(s["date_end"], field_name="sessions.date_end")

        parent_meeting = meetings_by_key.get(meeting_key)

        if session_name == "Sprint":
            sprint_count += 1
        if session_cancelled:
            cancelled_session_count += 1

        exclusion_reason: str | None = None
        if session_year != target_year:
            exclusion_reason = f"year_mismatch:{session_year}"
        elif parent_meeting is None:
            exclusion_reason = f"missing_parent_meeting:{meeting_key}"
        elif parent_meeting["is_testing"]:
            exclusion_reason = "testing_meeting"
        elif parent_meeting["is_cancelled"]:
            exclusion_reason = "cancelled_meeting"
        elif session_cancelled:
            exclusion_reason = "cancelled_session"
        elif not (session_name == "Race" and session_type == "Race"):
            exclusion_reason = f"non_gp_race_session:{session_name}/{session_type}"

        record = {
            "session_key": session_key,
            "meeting_key": meeting_key,
            "meeting_name": parent_meeting["meeting_name"] if parent_meeting else None,
            "country_name": s.get("country_name") or (parent_meeting["country_name"] if parent_meeting else None),
            "session_name": session_name,
            "session_type": session_type,
            "date_start_utc": start_utc.isoformat(),
            "date_end_utc": end_utc.isoformat(),
            "is_cancelled": session_cancelled,
        }

        if exclusion_reason is None:
            eligible_races.append(record)
        else:
            excluded_sessions.append({**record, "exclusion_reason": exclusion_reason})

    eligible_races.sort(key=lambda item: (item["date_start_utc"], item["session_key"]))
    excluded_sessions.sort(key=lambda item: (item["date_start_utc"], item["session_key"]))

    return {
        "target_year": target_year,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "race_endpoints": list(RACE_ENDPOINTS),
        "summary": {
            "total_meetings": len(meeting_catalog),
            "gp_meetings": sum(1 for m in meeting_catalog if not m["is_testing"] and m["year"] == target_year),
            "testing_meetings": testing_meeting_count,
            "cancelled_meetings": cancelled_meeting_count,
            "total_sessions": len(sessions),
            "eligible_race_sessions": len(eligible_races),
            "sprint_sessions": sprint_count,
            "cancelled_sessions": cancelled_session_count,
            "excluded_sessions": len(excluded_sessions),
        },
        "meetings": meeting_catalog,
        "eligible_race_sessions": eligible_races,
        "excluded_sessions": excluded_sessions,
    }
