"""Main entry point for the ApexLine Streamlit dashboard."""

import streamlit as st

from app.data_access.database import get_database_status


st.set_page_config(
    page_title="ApexLine | F1 Analytics",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Configure the dashboard navigation and application."""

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
        st.sidebar.success(
            f"Connected to {status['database']}"
        )
    except Exception as error:
        st.sidebar.error("Database connection failed.")
        st.sidebar.caption(str(error))

    navigation.run()


if __name__ == "__main__":
    main()