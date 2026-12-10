"""P5 regression: pages must degrade safely without season data or a database.

Needs no 2025 snapshot. The empty-database tests create and drop their own
temporary database, so loaded data is never touched.
"""

from __future__ import annotations

from pathlib import Path
import uuid

import pytest
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from streamlit.testing.v1 import AppTest

from src.analytics.query_runner import apply_views
from src.config import Settings
from src.database.connection import apply_schema

ROOT = Path(__file__).resolve().parents[2]
PAGES = ["season_dashboard", "race_explorer", "driver_profile", "team_comparison", "pit_wall"]
SECRET = "s3cret-must-not-leak"


def _run(page: str) -> AppTest:
    st.cache_data.clear()
    st.cache_resource.clear()
    return AppTest.from_file(str(ROOT / "app" / "pages" / f"{page}.py")).run(timeout=30)


def _visible_text(app: AppTest) -> str:
    groups = (app.error, app.warning, app.info, app.markdown, app.caption)
    return " ".join(str(el.value) for group in groups for el in group)


@pytest.fixture(scope="module")
def empty_database_url():
    base = make_url(str(Settings.from_env().database_url))
    name = f"apexline_p5_{uuid.uuid4().hex[:8]}"
    admin = create_engine(base, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f"CREATE DATABASE {name} ENCODING 'UTF8' TEMPLATE template0"))
    url = base.set(database=name)
    engine = create_engine(url)
    apply_schema(engine)
    apply_views(engine)
    engine.dispose()
    yield url.render_as_string(hide_password=False)
    st.cache_resource.clear()
    with admin.connect() as conn:
        conn.execute(text(f"DROP DATABASE {name} WITH (FORCE)"))
    admin.dispose()


@pytest.mark.parametrize("page", PAGES)
def test_page_handles_empty_database(page, empty_database_url, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", empty_database_url)
    app = _run(page)
    assert not app.exception


@pytest.mark.parametrize("page", PAGES)
def test_page_hides_secrets_when_database_is_down(page, monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        f"postgresql+psycopg://u:{SECRET}@127.0.0.1:1/none?connect_timeout=2",
    )
    app = _run(page)
    assert not app.exception
    assert app.error
    assert SECRET not in _visible_text(app)
