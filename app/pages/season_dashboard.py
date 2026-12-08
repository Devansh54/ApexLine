"""Season Dashboard page for ApexLine."""

import streamlit as st
import plotly.express as px

from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    st.title("🏆 2025 Formula 1 Season Dashboard")
    st.caption("Overall statistics and race winners for the 2025 season.")

    try:
        summary = run_analytics(contracts.get_season_summary)
        winners = run_analytics(contracts.get_season_winners)

        if summary.empty:
            st.warning("No season summary data is available.")
            return

        data = summary.iloc[0]

        # Season KPI metrics
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Races", int(data["total_races"]))
        col2.metric("Unique Winners", int(data["unique_winners"]))
        col3.metric(
            "Stationary Pit Stops",
            int(data["total_stationary_stops"]),
        )
        col4.metric(
            "Total Pit Records",
            int(data["total_pit_records"]),
        )

        st.divider()

        # Fastest pit stop information
        st.subheader("Fastest Stationary Pit Stop")

        fastest = data["fastest_stop_seconds"]

        if fastest is not None:
            st.metric(
                "Fastest Stop",
                f"{fastest} seconds",
                help="Fastest recorded stationary pit stop.",
            )

            st.caption(
                f"Record holder: {data['fastest_stop_holder']}"
            )

        st.divider()

        # Race winners table and chart
        st.subheader("Race Winners")

        if winners.empty:
            st.info("No race winner records are available.")

        else:
            st.dataframe(
                winners,
                use_container_width=True,
                hide_index=True,
            )

            # Calculate total wins for each driver
            driver_wins = (
                winners.groupby("driver_name")
                .size()
                .reset_index(name="wins")
                .sort_values("wins", ascending=False)
            )

            # Display race wins chart
            chart = px.bar(
                driver_wins,
                x="driver_name",
                y="wins",
                title="Race Wins by Driver",
                labels={
                    "driver_name": "Driver",
                    "wins": "Number of Wins",
                },
            )

            st.plotly_chart(chart, use_container_width=True)

    except Exception as error:
        st.error("Unable to load Season Dashboard data.")
        st.exception(error)


if __name__ == "__main__":
    main()