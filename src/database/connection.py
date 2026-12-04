"""Database engine construction and schema execution utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from sqlalchemy import Engine, create_engine, text

from src.config import PROJECT_ROOT, Settings


DEFAULT_SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


def create_db_engine(settings: Settings) -> Engine:
    """Create a SQLAlchemy Engine configured with pool_pre_ping for PostgreSQL."""
    return create_engine(settings.sqlalchemy_database_url(), pool_pre_ping=True)


def check_connection(engine: Engine) -> dict[str, str]:
    """Verify PostgreSQL connectivity and return database/user metadata."""
    with engine.connect() as conn:
        row = conn.execute(text("SELECT current_database(), current_user, version()")).fetchone()
    if row is None:
        raise RuntimeError("Database connectivity check returned no metadata row")
    return {
        "database": str(row[0]),
        "user": str(row[1]),
        "version": str(row[2]),
    }


def apply_schema(engine: Engine, schema_path: Optional[Path] = None) -> None:
    """Execute idempotent DDL script from sql/schema.sql inside a transaction."""
    target = schema_path or DEFAULT_SCHEMA_PATH
    ddl_sql = target.read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.exec_driver_sql(ddl_sql)
