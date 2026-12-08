"""Cached SQLAlchemy engine and health check for the ApexLine Streamlit app."""

from __future__ import annotations

import streamlit as st
from sqlalchemy import Engine

from src.config import Settings
from src.database.connection import check_connection, create_db_engine


@st.cache_resource
def get_engine() -> Engine:
    """Create and cache a single PostgreSQL SQLAlchemy Engine across reruns."""
    settings = Settings.from_env()
    return create_db_engine(settings)


def get_database_status() -> dict[str, str]:
    """Verify PostgreSQL connectivity and return database metadata."""
    engine = get_engine()
    return check_connection(engine)
