"""Atomic raw JSON snapshot persistence and ingestion audit logging."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional


class RawSnapshotStore:
    """Manages local git-ignored raw OpenF1 snapshots and run logs."""

    def __init__(self, raw_root: Path, year: int = 2025) -> None:
        self.raw_root = Path(raw_root)
        self.year = year
        self.year_dir = self.raw_root / f"year={year}"
        self.sessions_dir = self.year_dir / "sessions"
        self.audit_log_path = self.year_dir / "ingestion_runs.jsonl"

    def meetings_path(self) -> Path:
        return self.year_dir / "meetings.json"

    def sessions_path(self) -> Path:
        return self.year_dir / "sessions.json"

    def manifest_path(self) -> Path:
        return self.year_dir / "manifest.json"

    def reconciliation_path(self) -> Path:
        return self.year_dir / "reconciliation_report.json"

    def session_endpoint_path(self, session_key: int, endpoint: str) -> Path:
        return self.sessions_dir / f"session_{session_key}" / f"{endpoint}.json"

    @staticmethod
    def write_json_atomic(path: Path, payload: Any) -> None:
        """Write JSON atomically using a temporary file and os.replace."""
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = path.with_suffix(path.suffix + ".tmp")
        with open(tmp_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)

    @staticmethod
    def read_json(path: Path) -> Any:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)

    @classmethod
    def has_valid_list_snapshot(cls, path: Path) -> bool:
        """Return True if path exists and contains a valid JSON list."""
        if not path.exists() or not path.is_file():
            return False
        try:
            payload = cls.read_json(path)
        except (OSError, ValueError):
            return False
        return isinstance(payload, list)

    def append_run_record(
        self,
        *,
        run_id: str,
        endpoint: str,
        session_key: Optional[int],
        source: str,
        status: str,
        status_code: Optional[int],
        row_count: Optional[int],
        attempts: int,
        started_at_utc: str,
        completed_at_utc: str,
        error_message: Optional[str] = None,
    ) -> None:
        """Append one structured ingestion audit record to ingestion_runs.jsonl."""
        self.year_dir.mkdir(parents=True, exist_ok=True)
        entry = {
            "run_id": run_id,
            "endpoint": endpoint,
            "session_key": session_key,
            "source": source,
            "status": status,
            "status_code": status_code,
            "row_count": row_count,
            "attempts": attempts,
            "started_at_utc": started_at_utc,
            "completed_at_utc": completed_at_utc,
            "error_message": error_message,
        }
        with open(self.audit_log_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
