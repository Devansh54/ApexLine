"""Race Explorer page for ApexLine."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.charts import build_tyre_strategy_chart, style_apexline_chart
from app.components.theme import (
    inject_apexline_theme,
    render_race_banner,
    render_race_podium_cards,
    render_section_header,
    render_weather_telemetry_banner,
)
from app.components.ui_helpers import (
    build_team_color_map,
    format_classification_table,
    format_decimal,
    format_pit_stops_table,
    render_friendly_db_error,
    render_methodology_footer,
)
from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    inject_apexline_theme()
    st.title("Race Explorer")
    st.caption("Race-control classification, stationary pit stops, weather telemetry, and horizontal tyre stints.")

    try:
        races = run_analytics(contracts.get_race_selector)
    except Exception:
        render_friendly_db_error("Race Explorer")
        return

    if races.empty:
        st.warning("No Grand Prix race records are available.")
        render_methodology_footer()
        return

    race_options = {
        f"Round {int(row.round_number)} — {row.meeting_name} ({row.country_name})": int(row.session_key)
        for row in races.itertuples()
    }
    selected_race = st.selectbox("Select Grand Prix", options=list(race_options.keys()))
    session_key = race_options[selected_race]
    race_info = races.loc[races["session_key"] == session_key].iloc[0]

    render_race_banner(
        round_number=int(race_info["round_number"]),
        meeting_name=str(race_info["meeting_name"]),
        country_name=str(race_info["country_name"]),
        circuit_short_name=str(race_info["circuit_short_name"]),
        circuit_type=race_info.get("circuit_type"),
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Round", int(race_info["round_number"]))
    c2.metric("Country", str(race_info["country_name"]))
    c3.metric("Circuit", str(race_info["circuit_short_name"]))
    c4.metric("Circuit Type", str(race_info.get("circuit_type") or "Unknown"))

    try:
        classification = run_analytics(contracts.get_race_classification, session_key=session_key)
        pit_stops = run_analytics(contracts.get_race_pit_stops, session_key=session_key)
        weather = run_analytics(contracts.get_race_weather, session_key=session_key)
        tyre_stints = run_analytics(contracts.get_race_tyre_stints, session_key=session_key)
    except Exception:
        render_friendly_db_error("selected Grand Prix data")
        return

    all_teams = sorted(classification["team_name"].dropna().unique().tolist()) if not classification.empty else []
    all_drivers = sorted(classification["driver_name"].dropna().unique().tolist()) if not classification.empty else []

    f1, f2 = st.columns(2)
    selected_teams = f1.multiselect("Filter by Team (optional)", options=all_teams, default=[])
    selected_drivers = f2.multiselect("Filter by Driver (optional)", options=all_drivers, default=[])

    def _apply_filters(df: pd.DataFrame) -> pd.DataFrame:
        out = df
        if selected_teams and "team_name" in out.columns:
            out = out.loc[out["team_name"].isin(selected_teams)]
        if selected_drivers and "driver_name" in out.columns:
            out = out.loc[out["driver_name"].isin(selected_drivers)]
        return out

    filtered_classification = _apply_filters(classification)
    filtered_pits = _apply_filters(pit_stops)
    filtered_stints = _apply_filters(tyre_stints)

    results_tab, pit_tab, tyre_tab, weather_tab = st.tabs(
        ["Race Classification", "Pit Stops", "Tyre Strategy", "Weather Summary"]
    )

    with results_tab:
        render_section_header("Race Classification", "Top 3 podium cards plus full classified, DNF, DNS, and DSQ grid")
        if filtered_classification.empty:
            st.info("No classification records match the current filters.")
        else:
            render_race_podium_cards(filtered_classification)
            st.dataframe(format_classification_table(filtered_classification), width="stretch", hide_index=True)

            if {"driver_name", "points", "team_name"}.issubset(filtered_classification.columns):
                pts_df = filtered_classification.sort_values(
                    ["points", "position"], ascending=[False, True], na_position="last"
                )
                chart = px.bar(
                    pts_df,
                    x="driver_name",
                    y="points",
                    color="team_name",
                    color_discrete_map=build_team_color_map(pts_df),
                    labels={"driver_name": "Driver", "points": "Points", "team_name": "Team"},
                )
                style_apexline_chart(chart, title="Grand Prix Points Scored by Driver")
                chart.update_xaxes(tickangle=-35)
                st.plotly_chart(chart, width="stretch")

    with pit_tab:
        render_section_header("Pit Stop Analysis", "Stationary box duration separated cleanly from total pit-lane transit")
        if filtered_pits.empty:
            st.info("No pit stop records match the current filters.")
        else:
            valid_stationary = filtered_pits.dropna(subset=["stop_duration_seconds"])
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Pit-Lane Records", len(filtered_pits))
            m2.metric("Measured Stationary Stops", len(valid_stationary))
            fastest = valid_stationary["stop_duration_seconds"].min() if not valid_stationary.empty else None
            m3.metric("Fastest Stationary Stop", format_decimal(fastest, 3, " s"))

            if len(filtered_pits) > len(valid_stationary):
                st.caption(
                    f"Note: {len(filtered_pits) - len(valid_stationary)} pit-lane record(s) have `NULL` "
                    "stationary box duration (e.g., Safety Car pit-lane drive-throughs) and are excluded from stationary stop charts."
                )

            st.dataframe(format_pit_stops_table(filtered_pits), width="stretch", hide_index=True)

            if not valid_stationary.empty:
                sorted_stops = valid_stationary.sort_values("stop_duration_seconds", ascending=True).copy()
                chart = px.bar(
                    sorted_stops,
                    x="driver_name",
                    y="stop_duration_seconds",
                    color="team_name",
                    color_discrete_map=build_team_color_map(sorted_stops),
                    hover_data=["lap_number", "lane_duration_seconds"],
                    labels={
                        "driver_name": "Driver",
                        "stop_duration_seconds": "Stationary Stop (seconds)",
                        "team_name": "Team",
                    },
                )
                style_apexline_chart(chart, title="Measured Stationary Pit Stop Duration (seconds)")
                chart.update_xaxes(tickangle=-35)
                st.plotly_chart(chart, width="stretch")

    with tyre_tab:
        render_section_header("Tyre Strategy Timeline", "Compound strategy bars by race lap with invalid-bound protection")
        if filtered_stints.empty:
            st.info("No tyre stint records match the current filters.")
        else:
            strategy_fig, excluded_count = build_tyre_strategy_chart(filtered_stints, filtered_classification)
            if excluded_count > 0:
                st.warning(
                    f"{excluded_count} stint record(s) had missing or invalid lap bounds (`lap_end < lap_start`) "
                    "and were excluded from the stint bar timeline while remaining visible in the table below."
                )
            if strategy_fig is not None:
                st.plotly_chart(strategy_fig, width="stretch")
            else:
                st.info("No valid lap-range stints are available to plot for the current filters.")

            stint_table = pd.DataFrame(
                {
                    "Driver": filtered_stints["driver_name"],
                    "Team": filtered_stints["team_name"],
                    "Stint #": filtered_stints["stint_number"],
                    "Compound": filtered_stints["compound"].fillna("UNKNOWN"),
                    "Lap Start": filtered_stints["lap_start"],
                    "Lap End": filtered_stints["lap_end"],
                    "Valid Laps": filtered_stints["stint_laps"],
                    "Tyre Age at Start": filtered_stints["tyre_age_at_start"],
                    "Valid Range": filtered_stints["is_valid_lap_range"],
                }
            )
            st.dataframe(stint_table, width="stretch", hide_index=True)

    with weather_tab:
        render_section_header("Race Weather Summary", "Session environmental telemetry captured from weather observations")
        if weather.empty:
            st.info("No weather summary observations are available for this race.")
        else:
            w = weather.iloc[0]
            render_weather_telemetry_banner(
                had_rain=bool(w["had_rain"]),
                track_band=w["track_temperature_band"],
                observation_count=int(w["observation_count"]),
            )
            w1, w2, w3, w4 = st.columns(4)
            w1.metric("Avg Air Temp", format_decimal(w["avg_air_temp"], 1, " °C"))
            w2.metric("Avg Track Temp", format_decimal(w["avg_track_temp"], 1, " °C"))
            w3.metric("Max Track Temp", format_decimal(w.get("max_track_temp"), 1, " °C"))
            w4.metric("Avg Humidity", format_decimal(w["avg_humidity"], 1, " %"))

            w5, w6, w7 = st.columns(3)
            w5.metric("Rainfall Occurred", "Wet (Rain Observed)" if bool(w["had_rain"]) else "Dry (No Rain)")
            w6.metric("Track Temp Band", str(w["track_temperature_band"]))
            w7.metric("Observations", int(w["observation_count"]))
            st.caption("`had_rain` is a session-level boolean occurrence indicator, not a rainfall volume measure.")

    render_methodology_footer()


if __name__ == "__main__":
    main()
