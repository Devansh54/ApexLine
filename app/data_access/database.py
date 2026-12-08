"""Database access utilities for the ApexLine Streamlit dashboard."""

import streamlit as st
from sqlalchemy import Engine

from src.config import Settings
from src.database.connection import create_db_engine, check_connection


@st.cache_resource
def get_engine() -> Engine:
    """Create and cache the PostgreSQL database engine."""
    settings = Settings.from_env()
    return create_db_engine(settings)


def get_database_status() -> dict[str, str]:
    """Check database connectivity and return database information."""
    engine = get_engine()
    return check_connection(engine)