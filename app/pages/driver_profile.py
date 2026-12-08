"""Driver Profile page for ApexLine."""

import streamlit as st
import plotly.express as px

from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    st.title("👤 Driver Profile")
    st.caption("Explore individual driver performance in the 2025 season.")

    try:
        # Load available drivers
        drivers = run_analytics(contracts.get_driver_selector)

        if drivers.empty:
            st.warning("No driver records are available.")
            return

        driver_options = {
            f"{row.full_name} ({row.name_acronym})": int(row.driver_number)
            for row in drivers.itertuples()
        }

        selected_driver = st.selectbox(
            "Select Driver",
            options=list(driver_options.keys()),
        )

        driver_number = driver_options[selected_driver]

        driver_info = drivers.loc[
            drivers["driver_number"] == driver_number
        ].iloc[0]

        # Driver information
        col1, col2 = st.columns([1, 3])

        with col1:
            if driver_info["headshot_url"]:
                st.image(
                    driver_info["headshot_url"],
                    width=150,
                )

        with col2:
            st.subheader(driver_info["full_name"])
            st.write(f"**Driver Number:** {driver_number}")
            st.write(f"**Driver Acronym:** {driver_info['name_acronym']}")

        st.divider()

        # Load driver analytics
        kpis = run_analytics(
            contracts.get_driver_kpis,
            driver_number=driver_number,
        )

        history = run_analytics(
            contracts.get_driver_race_history,
            driver_number=driver_number,
        )

        if kpis.empty:
            st.warning("No KPI data available for this driver.")
            return

        data = kpis.iloc[0]

        # Driver KPI metrics
        st.subheader("Driver Performance Statistics")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Race Wins", int(data["wins"]))
        col2.metric("Podiums", int(data["podiums"]))
        col3.metric("DNFs", int(data["dnfs"]))
        col4.metric("Races Entered", int(data["races_entered"]))

        col5, col6, col7, col8 = st.columns(4)

        col5.metric("DNS", int(data["dns_count"]))
        col6.metric("Disqualifications", int(data["dsq_count"]))

        average_position = data["average_classified_position"]

        col7.metric(
            "Average Position",
            f"{average_position:.2f}"
            if average_position is not None
            else "N/A",
        )

        col8.metric(
            "Teams Raced For",
            int(data["teams_raced_for"]),
        )

        st.divider()

        # Race history
        st.subheader("Race-by-Race Performance")

        if history.empty:
            st.info("No race history available for this driver.")
        else:
            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True,
            )

            # Points scored across races
            points_chart = px.bar(
                history.sort_values("round_number"),
                x="meeting_name",
                y="points",
                title="Points Scored in Each Grand Prix",
                labels={
                    "meeting_name": "Grand Prix",
                    "points": "Points",
                },
            )

            st.plotly_chart(
                points_chart,
                use_container_width=True,
            )

            # Finishing position across races
            classified = history.dropna(subset=["position"])

            if not classified.empty:
                position_chart = px.line(
                    classified.sort_values("round_number"),
                    x="round_number",
                    y="position",
                    markers=True,
                    title="Finishing Position Across the Season",
                    labels={
                        "round_number": "Race Round",
                        "position": "Finishing Position",
                    },
                )

                position_chart.update_yaxes(autorange="reversed")

                st.plotly_chart(
                    position_chart,
                    use_container_width=True,
                )

    except Exception as error:
        st.error("Unable to load Driver Profile data.")
        st.exception(error)


if __name__ == "__main__":
    main()