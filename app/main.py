"""Main entry point for the ApexLine Streamlit analytics dashboard."""

from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))
_LOGO_PATH = _PROJECT_ROOT / "assets" / "apexline_mark.svg"

from app.components.theme import inject_apexline_theme, render_sidebar_brand  # noqa: E402
from app.data_access.database import get_database_status  # noqa: E402


st.set_page_config(
    page_title="ApexLine | 2025 F1 Pit Wall Analytics",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Configure global theme, navigation, database health badge, and cache controls."""
    inject_apexline_theme()
    if _LOGO_PATH.exists():
        st.logo(str(_LOGO_PATH))
    render_sidebar_brand()

    pages = {
        "Control Room": [
            st.Page(
                "pages/season_dashboard.py",
                title="Season Dashboard",
                icon=":material/space_dashboard:",
                default=True,
            ),
        ],
        "Telemetry Views": [
            st.Page(
                "pages/race_explorer.py",
                title="Race Explorer",
                icon=":material/flag:",
            ),
            st.Page(
                "pages/driver_profile.py",
                title="Driver Profile",
                icon=":material/person:",
            ),
            st.Page(
                "pages/team_comparison.py",
                title="Team Comparison",
                icon=":material/groups:",
            ),
            st.Page(
                "pages/pit_wall.py",
                title="Pit Wall Leaderboards",
                icon=":material/timer:",
            ),
        ],
    }

    navigation = st.navigation(pages)

    st.sidebar.divider()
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
