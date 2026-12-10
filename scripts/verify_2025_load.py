"""Read-only check of a loaded ApexLine database against the 2025 audit figures.

Usage (from the repository root, with .env configured):
    python scripts/verify_2025_load.py

Only SELECT statements are run, inside a READ ONLY transaction. Exit code 0 means every
check passed; 1 means at least one mismatch (the table shows which).
"""

from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text  # noqa: E402
from sqlalchemy.exc import SQLAlchemyError  # noqa: E402

from src.config import Settings  # noqa: E402
from src.database.connection import create_db_engine  # noqa: E402

EXPECTED_ROWS = {
    "meetings": 25,
    "sessions": 123,
    "drivers": 21,
    "teams": 10,
    "session_driver_entries": 479,
    "race_results": 479,
    "pit_stops": 821,
    "tyre_stints": 1318,
    "race_weather_summary": 24,
}
EXPECTED_VIEWS = {
    "v_gp_race_sessions",
    "v_pit_stops_analytics",
    "v_race_results_analytics",
    "v_race_weather_analytics",
    "v_tyre_stints_analytics",
}
EXPECTED_QUERIES = {
    "stationary pit stops (stop_duration_seconds IS NOT NULL)": (
        "SELECT count(*) FROM pit_stops WHERE stop_duration_seconds IS NOT NULL",
        702,
    ),
    "tyre stints with invalid lap bounds (is_valid_lap_range = false)": (
        "SELECT count(*) FROM tyre_stints WHERE is_valid_lap_range IS NOT TRUE",
        9,
    ),
}


def scalar(conn, sql: str):
    """Run one read-only query; return None (and reset the transaction) if it fails."""
    try:
        return conn.execute(text(sql)).scalar()
    except SQLAlchemyError:
        conn.rollback()
        conn.execute(text("SET TRANSACTION READ ONLY"))
        return None


def main() -> int:
    engine = create_db_engine(Settings.from_env())
    failures = 0
    with engine.connect() as conn:
        conn.execute(text("SET TRANSACTION READ ONLY"))
        print(f"Database: {conn.execute(text('SELECT current_database()')).scalar()}")
        print(f"Server:   {conn.execute(text('SHOW server_version')).scalar()}\n")
        print(f"{'check':<66}{'actual':>8}{'expected':>10}  result")
        for table, expected in EXPECTED_ROWS.items():
            actual = scalar(conn, f"SELECT count(*) FROM {table}")
            ok = actual == expected
            failures += not ok
            print(f"{'table ' + table:<66}{'ERROR' if actual is None else actual:>8}{expected:>10}  {'PASS' if ok else 'FAIL'}")
        for label, (sql, expected) in EXPECTED_QUERIES.items():
            actual = scalar(conn, sql)
            ok = actual == expected
            failures += not ok
            print(f"{label:<66}{'ERROR' if actual is None else actual:>8}{expected:>10}  {'PASS' if ok else 'FAIL'}")
        present = {
            row[0]
            for row in conn.execute(
                text("SELECT table_name FROM information_schema.views WHERE table_schema = 'public'")
            )
        }
        for view in sorted(EXPECTED_VIEWS):
            ok = view in present
            failures += not ok
            print(f"{'view ' + view:<66}{'present' if ok else 'missing':>8}{'present':>10}  {'PASS' if ok else 'FAIL'}")
    print(f"\n{'ALL CHECKS PASSED' if not failures else str(failures) + ' CHECK(S) FAILED'}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
