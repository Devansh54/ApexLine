"""Team Comparison page for ApexLine."""

import streamlit as st
import plotly.express as px

from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    st.title("🏎️ Team Comparison")
    st.caption("Compare Formula 1 team performance during the 2025 season.")

    try:
        teams = run_analytics(contracts.get_team_comparison)

        if teams.empty:
            st.warning("No team comparison data is available.")
            return

        # Team performance table
        st.subheader("2025 Team Performance")

        st.dataframe(
            teams,
            use_container_width=True,
            hide_index=True,
        )

        st.divider()

        # Championship points chart
        st.subheader("Championship Points Comparison")

        points_chart = px.bar(
            teams.sort_values("total_gp_points", ascending=False),
            x="team_name",
            y="total_gp_points",
            color="team_name",
            title="Total Points by Team",
            labels={
                "team_name": "Formula 1 Team",
                "total_gp_points": "Total Points",
            },
            color_discrete_map={
                f"{row.team_name}": f"#{row.team_colour}"
                for row in teams.itertuples()
                if row.team_colour
            },
        )

        st.plotly_chart(
            points_chart,
            use_container_width=True,
        )

        st.divider()

        # Race wins and podiums
        st.subheader("Race Wins and Podiums")

        performance = teams.melt(
            id_vars=["team_name"],
            value_vars=["wins", "podiums"],
            var_name="performance_type",
            value_name="count",
        )

        performance_chart = px.bar(
            performance,
            x="team_name",
            y="count",
            color="performance_type",
            barmode="group",
            title="Team Wins and Podium Finishes",
            labels={
                "team_name": "Team",
                "count": "Number of Finishes",
                "performance_type": "Performance",
            },
        )

        st.plotly_chart(
            performance_chart,
            use_container_width=True,
        )

        st.divider()

        # Pit stop comparison
        st.subheader("Pit Stop Performance")

        pit_chart = px.bar(
            teams.sort_values(
                "avg_stop_duration_seconds",
                ascending=True,
            ),
            x="team_name",
            y="avg_stop_duration_seconds",
            color="team_name",
            title="Average Stationary Pit Stop Duration",
            labels={
                "team_name": "Team",
                "avg_stop_duration_seconds": "Average Duration (seconds)",
            },
            color_discrete_map={
                f"{row.team_name}": f"#{row.team_colour}"
                for row in teams.itertuples()
                if row.team_colour
            },
        )

        st.plotly_chart(
            pit_chart,
            use_container_width=True,
        )

        st.divider()

        # Race incident comparison
        st.subheader("Race Reliability")

        incidents = teams.melt(
            id_vars=["team_name"],
            value_vars=["dnf_count", "dns_count", "dsq_count"],
            var_name="incident_type",
            value_name="count",
        )

        incident_chart = px.bar(
            incidents,
            x="team_name",
            y="count",
            color="incident_type",
            barmode="group",
            title="DNF, DNS and Disqualification Records",
            labels={
                "team_name": "Team",
                "count": "Number of Incidents",
                "incident_type": "Incident Type",
            },
        )

        st.plotly_chart(
            incident_chart,
            use_container_width=True,
        )

    except Exception as error:
        st.error("Unable to load Team Comparison data.")
        st.exception(error)


if __name__ == "__main__":
    main()