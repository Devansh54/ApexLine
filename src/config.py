"""Configuration management for ApexLine pipelines and services."""

from __future__ import annotations

from dataclasses import dataclass, field
import logging
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _parse_int(value: str, name: str, minimum: int = 0) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ValueError(f"Configuration '{name}' must be an integer, got {value!r}") from exc
    if parsed < minimum:
        raise ValueError(f"Configuration '{name}' must be >= {minimum}, got {parsed}")
    return parsed


def _parse_float(value: str, name: str, minimum: float = 0.0) -> float:
    try:
        parsed = float(value)
    except ValueError as exc:
        raise ValueError(f"Configuration '{name}' must be a float, got {value!r}") from exc
    if parsed < minimum:
        raise ValueError(f"Configuration '{name}' must be >= {minimum}, got {parsed}")
    return parsed


@dataclass(frozen=True)
class Settings:
    """Immutable application and pipeline settings loaded from environment."""

    openf1_base_url: str
    target_year: int
    request_delay_seconds: float
    request_timeout_seconds: float
    max_retries: int
    backoff_base_seconds: float
    raw_data_dir: Path
    processed_data_dir: Path
    log_level: str
    database_url: Optional[str] = field(default=None, repr=False)
    db_host: str = "127.0.0.1"
    db_port: int = 5433
    db_name: str = "apexline"
    db_user: Optional[str] = None
    db_password: Optional[str] = field(default=None, repr=False)

    def sqlalchemy_database_url(self) -> str | URL:
        """Return a SQLAlchemy-compatible PostgreSQL URL without exposing secrets in repr."""
        if self.database_url:
            return self.database_url
        if not self.db_user or not self.db_password:
            raise ValueError(
                "Database credentials not configured: set DATABASE_URL or DB_USER and DB_PASSWORD."
            )
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )

    @classmethod
    def from_env(
        cls,
        env_file: Optional[Path] = None,
        project_root: Path = PROJECT_ROOT,
    ) -> "Settings":
        """Load configuration from environment variables (and optional .env file)."""
        target_env = env_file if env_file is not None else project_root / ".env"
        if target_env.exists():
            load_dotenv(dotenv_path=target_env, override=False)

        base_url = os.getenv("OPENF1_BASE_URL", "https://api.openf1.org/v1").strip().rstrip("/")
        if not base_url.startswith(("http://", "https://")):
            raise ValueError(f"Invalid OPENF1_BASE_URL: {base_url!r}")

        raw_dir_value = os.getenv("RAW_DATA_DIR", "data/raw").strip()
        processed_dir_value = os.getenv("PROCESSED_DATA_DIR", "data/processed").strip()
        raw_dir = Path(raw_dir_value)
        processed_dir = Path(processed_dir_value)
        if not raw_dir.is_absolute():
            raw_dir = project_root / raw_dir
        if not processed_dir.is_absolute():
            processed_dir = project_root / processed_dir

        log_level = os.getenv("LOG_LEVEL", "INFO").strip().upper()
        if log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError(f"Unsupported LOG_LEVEL: {log_level!r}")

        return cls(
            openf1_base_url=base_url,
            target_year=_parse_int(os.getenv("OPENF1_TARGET_YEAR", "2025"), "OPENF1_TARGET_YEAR", minimum=2023),
            request_delay_seconds=_parse_float(
                os.getenv("REQUEST_DELAY_SECONDS", "2.1"), "REQUEST_DELAY_SECONDS", minimum=0.0
            ),
            request_timeout_seconds=_parse_float(
                os.getenv("REQUEST_TIMEOUT_SECONDS", "30"), "REQUEST_TIMEOUT_SECONDS", minimum=0.1
            ),
            max_retries=_parse_int(os.getenv("OPENF1_MAX_RETRIES", "3"), "OPENF1_MAX_RETRIES", minimum=0),
            backoff_base_seconds=_parse_float(
                os.getenv("OPENF1_BACKOFF_BASE_SECONDS", "2.0"), "OPENF1_BACKOFF_BASE_SECONDS", minimum=0.0
            ),
            raw_data_dir=raw_dir,
            processed_data_dir=processed_dir,
            log_level=log_level,
            database_url=os.getenv("DATABASE_URL") or None,
            db_host=os.getenv("DB_HOST", "127.0.0.1").strip(),
            db_port=_parse_int(os.getenv("DB_PORT", "5433"), "DB_PORT", minimum=1),
            db_name=os.getenv("DB_NAME", "apexline").strip(),
            db_user=os.getenv("DB_USER") or None,
            db_password=os.getenv("DB_PASSWORD") or None,
        )


def configure_logging(level: str = "INFO") -> None:
    """Configure consistent application-wide logging without duplicating handlers."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(
            level=numeric_level,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        )
    else:
        root_logger.setLevel(numeric_level)
