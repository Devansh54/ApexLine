"""Reusable runner and view manager for ApexLine P3 SQL analytics."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any, Optional

import pandas as pd
from sqlalchemy import Engine, text

from src.config import Settings
from src.database.connection import create_db_engine


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SQL_FILE = PROJECT_ROOT / "sql" / "queries.sql"
VIEWS_FILE = PROJECT_ROOT / "sql" / "views.sql"

_QUERY_HEADER_RE = re.compile(r"(?m)^-- Q(\d{2}):\s*(.+)$")
_DEFAULT_QUERY_PARAMS: dict[int, dict[str, Any]] = {
    4: {"meeting_name": None},
    14: {"driver_number": None},
}


def apply_views(
    engine: Optional[Engine] = None,
    views_path: Optional[Path] = None,
) -> None:
    """Apply idempotent analytical views from sql/views.sql to PostgreSQL."""
    target = views_path or VIEWS_FILE
    ddl_sql = target.read_text(encoding="utf-8-sig")
    owns_engine = engine is None
    db_engine = engine or create_db_engine(Settings.from_env())
    try:
        with db_engine.begin() as conn:
            conn.exec_driver_sql(ddl_sql)
    finally:
        if owns_engine:
            db_engine.dispose()


def list_queries(sql_path: Optional[Path] = None) -> list[tuple[int, str]]:
    """Return all available query numbers and titles from sql/queries.sql."""
    target = sql_path or SQL_FILE
    sql = target.read_text(encoding="utf-8-sig")
    return [(int(match.group(1)), match.group(2).strip()) for match in _QUERY_HEADER_RE.finditer(sql)]


def get_query_sql(query_number: int, sql_path: Optional[Path] = None) -> str:
    """Extract the SQL text for a numbered query (1..26)."""
    if not isinstance(query_number, int) or isinstance(query_number, bool) or not 1 <= query_number <= 26:
        raise ValueError("Query number must be an integer between 1 and 26.")

    target = sql_path or SQL_FILE
    sql = target.read_text(encoding="utf-8-sig")
    matches = list(_QUERY_HEADER_RE.finditer(sql))

    for index, match in enumerate(matches):
        if int(match.group(1)) == query_number:
            start = match.end()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(sql)
            return sql[start:end].strip()

    raise ValueError(f"Query Q{query_number:02d} was not found.")


def run_query(
    query_number: int,
    params: Optional[dict[str, Any]] = None,
    *,
    engine: Optional[Engine] = None,
) -> pd.DataFrame:
    """Execute one numbered analytics query against PostgreSQL and return a DataFrame."""
    query = get_query_sql(query_number)
    bound_params = dict(_DEFAULT_QUERY_PARAMS.get(query_number, {}))
    if params:
        bound_params.update(params)

    owns_engine = engine is None
    db_engine = engine or create_db_engine(Settings.from_env())
    try:
        with db_engine.connect() as connection:
            return pd.read_sql_query(text(query), connection, params=bound_params or None)
    finally:
        if owns_engine:
            db_engine.dispose()
