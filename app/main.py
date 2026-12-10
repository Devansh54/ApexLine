"""Main entry point for the ApexLine Streamlit analytics dashboard."""

from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st

_PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from app.data_access.database import get_database_status  # noqa: E402


st.set_page_config(
    page_title="ApexLine | 2025 F1 Pit Wall Analytics",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Configure navigation, database health badge, and cache controls."""
    st.sidebar.title("🏎️ ApexLine")
    st.sidebar.caption("Formula 1 Analytics | 2025 Season")

    pages = {
        "Overview": [
            st.Page(
                "pages/season_dashboard.py",
                title="Season Dashboard",
                icon="🏆",
                default=True,
            ),
        ],
        "Race Analysis": [
            st.Page(
                "pages/race_explorer.py",
                title="Race Explorer",
                icon="🏁",
            ),
            st.Page(
                "pages/driver_profile.py",
                title="Driver Profile",
                icon="👤",
            ),
            st.Page(
                "pages/team_comparison.py",
                title="Team Comparison",
                icon="🏎️",
            ),
            st.Page(
                "pages/pit_wall.py",
                title="Pit Wall Leaderboards",
                icon="⏱️",
            ),
        ],
    }

    navigation = st.navigation(pages)

    try:
        status = get_database_status()
        st.sidebar.success(f"Database connected: `{status['database']}`")
    except Exception:
        st.sidebar.error("Database unavailable. Check `apexline-postgres` and `.env`.")

    if st.sidebar.button("Refresh Cached Data", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    navigation.run()


if __name__ == "__main__":
    main()
