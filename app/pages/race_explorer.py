"""Race Explorer page for ApexLine."""

import streamlit as st
import plotly.express as px

from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    st.title("🏁 Race Explorer")
    st.caption("Explore race results, pit stops, weather and tyre strategies.")

    try:
        races = run_analytics(contracts.get_race_selector)

        if races.empty:
            st.warning("No race records are available.")
            return

        # Race selection
        race_options = {
            f"Round {row.round_number} - {row.meeting_name}":
                int(row.session_key)
            for row in races.itertuples()
        }

        selected_race = st.selectbox(
            "Select Grand Prix",
            options=list(race_options.keys()),
        )

        session_key = race_options[selected_race]

        race_info = races.loc[
            races["session_key"] == session_key
        ].iloc[0]

        st.subheader(race_info["meeting_name"])

        col1, col2, col3 = st.columns(3)
        col1.metric("Round", int(race_info["round_number"]))
        col2.metric("Country", race_info["country_name"])
        col3.metric("Circuit", race_info["circuit_short_name"])

        st.divider()

        # Load selected race data
        classification = run_analytics(
            contracts.get_race_classification,
            session_key=session_key,
        )

        pit_stops = run_analytics(
            contracts.get_race_pit_stops,
            session_key=session_key,
        )

        weather = run_analytics(
            contracts.get_race_weather,
            session_key=session_key,
        )

        tyre_stints = run_analytics(
            contracts.get_race_tyre_stints,
            session_key=session_key,
        )

        # Tabs for race analysis
        results_tab, pit_tab, weather_tab, tyre_tab = st.tabs(
            ["Race Classification", "Pit Stops", "Weather", "Tyre Strategy"]
        )

        # Race classification
        with results_tab:
            st.subheader("Race Classification")

            if classification.empty:
                st.info("No classification data available.")
            else:
                st.dataframe(
                    classification,
                    use_container_width=True,
                    hide_index=True,
                )

                if {"driver_name", "points"}.issubset(classification.columns):
                    chart = px.bar(
                        classification.sort_values(
                            "points", ascending=False
                        ),
                        x="driver_name",
                        y="points",
                        color="team_name",
                        title="Points Scored by Drivers",
                        labels={
                            "driver_name": "Driver",
                            "points": "Points",
                            "team_name": "Team",
                        },
                    )

                    st.plotly_chart(
                        chart,
                        use_container_width=True,
                    )

        # Pit stop analysis
        with pit_tab:
            st.subheader("Pit Stop Analysis")

            if pit_stops.empty:
                st.info("No pit stop records available.")
            else:
                col1, col2 = st.columns(2)

                col1.metric("Total Pit Records", len(pit_stops))

                if "stop_duration_seconds" in pit_stops.columns:
                    fastest = pit_stops[
                        "stop_duration_seconds"
                    ].min()

                    if fastest is not None:
                        col2.metric(
                            "Fastest Stationary Stop",
                            f"{fastest:.2f} sec",
                        )

                st.dataframe(
                    pit_stops,
                    use_container_width=True,
                    hide_index=True,
                )

                if {
                    "driver_name",
                    "stop_duration_seconds",
                }.issubset(pit_stops.columns):
                    chart = px.bar(
                        pit_stops,
                        x="driver_name",
                        y="stop_duration_seconds",
                        color="team_name",
                        title="Stationary Pit Stop Duration",
                        labels={
                            "driver_name": "Driver",
                            "stop_duration_seconds": "Stop Duration (seconds)",
                        },
                    )

                    st.plotly_chart(
                        chart,
                        use_container_width=True,
                    )

        # Weather analysis
        with weather_tab:
            st.subheader("Race Weather Conditions")

            if weather.empty:
                st.info("No weather records available.")
            else:
                weather_data = weather.iloc[0]

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Average Air Temperature",
                    f"{weather_data['avg_air_temp']:.1f} °C"
                    if weather_data["avg_air_temp"] is not None
                    else "N/A",
                )

                col2.metric(
                    "Average Track Temperature",
                    f"{weather_data['avg_track_temp']:.1f} °C"
                    if weather_data["avg_track_temp"] is not None
                    else "N/A",
                )

                col3.metric(
                    "Average Humidity",
                    f"{weather_data['avg_humidity']:.1f}%"
                    if weather_data["avg_humidity"] is not None
                    else "N/A",
                )

                st.write(
                    "**Rain observed:**",
                    "Yes" if weather_data["had_rain"] else "No",
                )

                st.write(
                    "**Track Temperature Band:**",
                    weather_data["track_temperature_band"],
                )

                st.dataframe(
                    weather,
                    use_container_width=True,
                    hide_index=True,
                )

        # Tyre strategy analysis
        with tyre_tab:
            st.subheader("Tyre Stint Analysis")

            if tyre_stints.empty:
                st.info("No tyre stint records available.")
            else:
                st.dataframe(
                    tyre_stints,
                    use_container_width=True,
                    hide_index=True,
                )

                if {
                    "compound",
                    "stint_laps",
                }.issubset(tyre_stints.columns):
                    valid_stints = tyre_stints.dropna(
                        subset=["stint_laps", "compound"]
                    )

                    if not valid_stints.empty:
                        chart = px.bar(
                            valid_stints,
                            x="compound",
                            y="stint_laps",
                            color="team_name",
                            title="Tyre Stint Length by Compound",
                            labels={
                                "compound": "Tyre Compound",
                                "stint_laps": "Number of Laps",
                            },
                        )

                        st.plotly_chart(
                            chart,
                            use_container_width=True,
                        )

    except Exception as error:
        st.error("Unable to load Race Explorer data.")
        st.exception(error)


if __name__ == "__main__":
    main()