"""Reusable runner for ApexLine SQL analytics queries."""

import re
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.config import Settings
from src.database.connection import create_db_engine


SQL_FILE = Path(__file__).resolve().parents[2] / "sql" / "queries.sql"


def list_queries():
    """Return all available query numbers and titles."""
    sql = SQL_FILE.read_text(encoding="utf-8-sig")

    return [
        (int(match.group(1)), match.group(2).strip())
        for match in re.finditer(
            r"(?m)^-- Q(\d{2}):\s*(.+)$",
            sql
        )
    ]


def run_query(query_number: int) -> pd.DataFrame:
    """Execute one numbered analytics query and return its results."""
    if not isinstance(query_number, int) or not 1 <= query_number <= 26:
        raise ValueError("Query number must be between 1 and 26.")

    sql = SQL_FILE.read_text(encoding="utf-8-sig")

    matches = list(
        re.finditer(r"(?m)^-- Q(\d{2}):\s*(.+)$", sql)
    )

    for index, match in enumerate(matches):
        if int(match.group(1)) == query_number:
            start = match.end()
            end = (
                matches[index + 1].start()
                if index + 1 < len(matches)
                else len(sql)
            )

            query = sql[start:end].strip()

            engine = create_db_engine(Settings.from_env())
            try:
                with engine.connect() as connection:
                    return pd.read_sql_query(text(query), connection)
            finally:
                engine.dispose()

    raise ValueError(f"Query Q{query_number:02d} was not found.")
