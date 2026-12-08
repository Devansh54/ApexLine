"""Pit Wall Leaderboards page for ApexLine."""

import streamlit as st
import plotly.express as px

from app.data_access.analytics import run_analytics
from src.analytics import contracts


def get_team_colors(data):
    """Create a Plotly color map using team colors from the database."""
    return {
        row["team_name"]: f"#{row['team_colour']}"
        for _, row in data[["team_name", "team_colour"]]
        .dropna()
        .drop_duplicates()
        .iterrows()
        if row["team_colour"]
    }


def main() -> None:
    st.title("⏱️ Pit Wall Leaderboards")
    st.caption(
        "Explore the fastest pit stops, longest tyre stints "
        "and pit stop activity across the 2025 Formula 1 season."
    )

    try:
        # Leaderboard settings
        col1, col2 = st.columns(2)

        with col1:
            fastest_limit = st.slider(
                "Fastest pit stops to display",
                min_value=5,
                max_value=20,
                value=10,
            )

        with col2:
            stint_limit = st.slider(
                "Longest tyre stints to display",
                min_value=5,
                max_value=20,
                value=10,
            )

        # Load data using existing P3 analytics contracts
        fastest_stops = run_analytics(
            contracts.get_fastest_stationary_stops,
            limit=fastest_limit,
        )

        longest_stints = run_analytics(
            contracts.get_longest_valid_stints,
            limit=stint_limit,
        )

        pit_stops_per_race = run_analytics(
            contracts.get_pit_stops_per_race,
            limit=24,
        )

        # Summary metrics
        st.subheader("Pit Stop Season Overview")

        col1, col2, col3 = st.columns(3)

        total_records = (
            int(pit_stops_per_race["total_pit_records"].sum())
            if not pit_stops_per_race.empty
            else 0
        )

        total_stationary = (
            int(
                pit_stops_per_race[
                    "measured_stationary_stops"
                ].sum()
            )
            if not pit_stops_per_race.empty
            else 0
        )

        fastest_time = (
            fastest_stops["stop_duration_seconds"].min()
            if not fastest_stops.empty
            else None
        )

        col1.metric("Total Pit Records", total_records)
        col2.metric("Measured Stationary Stops", total_stationary)
        col3.metric(
            "Fastest Stationary Stop",
            f"{fastest_time:.2f} sec"
            if fastest_time is not None
            else "N/A",
        )

        st.divider()

        # Tabs for the three leaderboards
        fastest_tab, stint_tab, race_tab = st.tabs(
            [
                "Fastest Pit Stops",
                "Longest Tyre Stints",
                "Pit Stops by Race",
            ]
        )

        # 1. Fastest stationary pit stops
        with fastest_tab:
            st.subheader("Fastest Stationary Pit Stops")

            if fastest_stops.empty:
                st.info("No stationary pit stop records available.")

            else:
                display_fastest = fastest_stops.copy()

                display_fastest.insert(
                    0,
                    "Rank",
                    range(1, len(display_fastest) + 1),
                )

                st.dataframe(
                    display_fastest,
                    use_container_width=True,
                    hide_index=True,
                )

                chart = px.bar(
                    fastest_stops.sort_values(
                        "stop_duration_seconds",
                        ascending=True,
                    ),
                    x="driver_name",
                    y="stop_duration_seconds",
                    color="team_name",
                    hover_data=[
                        "meeting_name",
                        "lap_number",
                        "lane_duration_seconds",
                    ],
                    title="Fastest Stationary Pit Stop Times",
                    labels={
                        "driver_name": "Driver",
                        "stop_duration_seconds": "Stop Duration (seconds)",
                        "team_name": "Team",
                    },
                    color_discrete_map=get_team_colors(fastest_stops),
                )

                st.plotly_chart(
                    chart,
                    use_container_width=True,
                )

        # 2. Longest valid tyre stints
        with stint_tab:
            st.subheader("Longest Valid Tyre Stints")

            if longest_stints.empty:
                st.info("No valid tyre stint records available.")

            else:
                display_stints = longest_stints.copy()

                display_stints.insert(
                    0,
                    "Rank",
                    range(1, len(display_stints) + 1),
                )

                st.dataframe(
                    display_stints,
                    use_container_width=True,
                    hide_index=True,
                )

                chart = px.bar(
                    longest_stints.sort_values(
                        "stint_laps",
                        ascending=False,
                    ),
                    x="driver_name",
                    y="stint_laps",
                    color="compound",
                    hover_data=[
                        "meeting_name",
                        "team_name",
                        "stint_number",
                        "lap_start",
                        "lap_end",
                    ],
                    title="Longest Tyre Stints by Driver",
                    labels={
                        "driver_name": "Driver",
                        "stint_laps": "Stint Length (laps)",
                        "compound": "Tyre Compound",
                    },
                )

                st.plotly_chart(
                    chart,
                    use_container_width=True,
                )

        # 3. Pit stop activity by race
        with race_tab:
            st.subheader("Pit Stop Records by Grand Prix")

            if pit_stops_per_race.empty:
                st.info("No pit stop records available.")

            else:
                race_data = pit_stops_per_race.sort_values(
                    "round_number"
                ).copy()

                st.dataframe(
                    race_data,
                    use_container_width=True,
                    hide_index=True,
                )

                chart = px.bar(
                    race_data,
                    x="meeting_name",
                    y="total_pit_records",
                    hover_data=[
                        "country_name",
                        "measured_stationary_stops",
                    ],
                    title="Total Pit Records by Grand Prix",
                    labels={
                        "meeting_name": "Grand Prix",
                        "total_pit_records": "Total Pit Records",
                    },
                )

                chart.update_xaxes(tickangle=-45)

                st.plotly_chart(
                    chart,
                    use_container_width=True,
                )

                comparison_chart = px.bar(
                    race_data,
                    x="meeting_name",
                    y="measured_stationary_stops",
                    title="Measured Stationary Stops by Grand Prix",
                    labels={
                        "meeting_name": "Grand Prix",
                        "measured_stationary_stops": (
                            "Measured Stationary Stops"
                        ),
                    },
                )

                comparison_chart.update_xaxes(tickangle=-45)

                st.plotly_chart(
                    comparison_chart,
                    use_container_width=True,
                )

    except Exception as error:
        st.error("Unable to load Pit Wall Leaderboards data.")
        st.exception(error)


if __name__ == "__main__":
    main()