"""Pit Wall Leaderboards and Strategy/Weather Context page for ApexLine."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.ui_helpers import (
    COMPOUND_COLORS,
    build_team_color_map,
    format_decimal,
    render_friendly_db_error,
    render_methodology_footer,
)
from app.data_access.analytics import run_analytics, run_numbered_query
from src.analytics import contracts


def main() -> None:
    st.title("⏱️ Pit Wall Leaderboards")
    st.caption(
        "Filter fastest stationary stops, longest valid tyre stints, pit activity by race, and observational strategy/weather trends."
    )

    try:
        races = run_analytics(contracts.get_race_selector)
        drivers = run_analytics(contracts.get_driver_selector)
        teams = run_analytics(contracts.get_team_comparison)
    except Exception:
        render_friendly_db_error("Pit Wall filter options")
        return

    race_map = {"All Races": None}
    if not races.empty:
        for row in races.itertuples():
            race_map[f"Round {int(row.round_number)} — {row.meeting_name}"] = int(row.session_key)

    team_options = ["All Teams"] + (sorted(teams["team_name"].tolist()) if not teams.empty else [])

    driver_map = {"All Drivers": None}
    if not drivers.empty:
        for row in drivers.itertuples():
            driver_map[f"{row.full_name} (#{int(row.driver_number)})"] = int(row.driver_number)

    compound_options = ["All Compounds", "SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"]

    f1, f2, f3, f4, f5 = st.columns([2, 2, 2, 1.5, 1.5])
    selected_race_label = f1.selectbox("Race Filter", options=list(race_map.keys()))
    selected_team_label = f2.selectbox("Team Filter", options=team_options)
    selected_driver_label = f3.selectbox("Driver Filter", options=list(driver_map.keys()))
    selected_compound = f4.selectbox("Tyre Compound (Stints)", options=compound_options)
    top_n = f5.slider("Top N", min_value=5, max_value=25, value=10)

    session_filter = race_map[selected_race_label]
    team_filter = None if selected_team_label == "All Teams" else selected_team_label
    driver_filter = driver_map[selected_driver_label]
    compound_filter = None if selected_compound == "All Compounds" else selected_compound

    try:
        fastest_stops = run_analytics(
            contracts.get_fastest_stationary_stops,
            limit=top_n,
            session_key=session_filter,
            driver_number=driver_filter,
            team_name=team_filter,
        )
        longest_stints = run_analytics(
            contracts.get_longest_valid_stints,
            limit=top_n,
            session_key=session_filter,
            driver_number=driver_filter,
            team_name=team_filter,
            compound=compound_filter,
        )
        pit_stops_per_race = run_analytics(
            contracts.get_pit_stops_per_race,
            limit=24,
            session_key=session_filter,
            driver_number=driver_filter,
            team_name=team_filter,
        )
    except Exception:
        render_friendly_db_error("Pit Wall Leaderboards")
        return

    st.divider()
    m1, m2, m3 = st.columns(3)
    total_records = int(pit_stops_per_race["total_pit_records"].sum()) if not pit_stops_per_race.empty else 0
    total_stationary = (
        int(pit_stops_per_race["measured_stationary_stops"].sum()) if not pit_stops_per_race.empty else 0
    )
    fastest_time = (
        fastest_stops["stop_duration_seconds"].min()
        if not fastest_stops.empty and "stop_duration_seconds" in fastest_stops.columns
        else None
    )
    m1.metric("Filtered Pit-Lane Records", total_records)
    m2.metric("Filtered Stationary Stops", total_stationary)
    m3.metric("Fastest Stationary Stop", format_decimal(fastest_time, 3, " s"))

    fastest_tab, stint_tab, race_tab, context_tab = st.tabs(
        ["Fastest Stationary Stops", "Longest Valid Stints", "Pit Stops by Race", "Strategy & Weather Context"]
    )

    with fastest_tab:
        st.subheader("Fastest Stationary Pit Stops")
        if fastest_stops.empty:
            st.info("No stationary pit-stop records match the selected filters.")
        else:
            disp_fast = fastest_stops.copy()
            disp_fast.insert(0, "Rank", range(1, len(disp_fast) + 1))
            st.dataframe(
                disp_fast[
                    [
                        "Rank",
                        "meeting_name",
                        "driver_name",
                        "team_name",
                        "lap_number",
                        "stop_duration_seconds",
                        "lane_duration_seconds",
                    ]
                ],
                width="stretch",
                hide_index=True,
            )
            chart = px.bar(
                disp_fast.sort_values("stop_duration_seconds", ascending=True),
                x="stop_duration_seconds",
                y="driver_name",
                orientation="h",
                color="team_name",
                color_discrete_map=build_team_color_map(disp_fast),
                hover_data=["meeting_name", "lap_number", "lane_duration_seconds"],
                title="Fastest Stationary Box Times (seconds)",
                labels={
                    "driver_name": "Driver",
                    "stop_duration_seconds": "Stationary Stop (seconds)",
                    "team_name": "Team",
                },
            )
            chart.update_yaxes(autorange="reversed")
            st.plotly_chart(chart, width="stretch")

    with stint_tab:
        st.subheader("Longest Valid Tyre Stints")
        if longest_stints.empty:
            st.info("No valid tyre stints match the selected filters.")
        else:
            disp_stint = longest_stints.copy()
            disp_stint.insert(0, "Rank", range(1, len(disp_stint) + 1))
            st.dataframe(
                disp_stint[
                    [
                        "Rank",
                        "meeting_name",
                        "driver_name",
                        "team_name",
                        "compound",
                        "stint_number",
                        "lap_start",
                        "lap_end",
                        "stint_laps",
                        "tyre_age_at_start",
                    ]
                ],
                width="stretch",
                hide_index=True,
            )
            chart = px.bar(
                disp_stint.sort_values("stint_laps", ascending=False),
                x="stint_laps",
                y="driver_name",
                orientation="h",
                color="compound",
                color_discrete_map=COMPOUND_COLORS,
                hover_data=["meeting_name", "team_name", "lap_start", "lap_end"],
                title="Longest Valid Tyre Stints (laps)",
                labels={"driver_name": "Driver", "stint_laps": "Stint Length (laps)", "compound": "Compound"},
            )
            chart.update_yaxes(autorange="reversed")
            st.plotly_chart(chart, width="stretch")

    with race_tab:
        st.subheader("Pit Stop Activity by Grand Prix")
        if pit_stops_per_race.empty:
            st.info("No race pit-stop totals match the selected filters.")
        else:
            st.dataframe(
                pit_stops_per_race[
                    ["round_number", "meeting_name", "country_name", "total_pit_records", "measured_stationary_stops"]
                ],
                width="stretch",
                hide_index=True,
            )
            melted = pit_stops_per_race.sort_values("round_number").melt(
                id_vars=["meeting_name"],
                value_vars=["total_pit_records", "measured_stationary_stops"],
                var_name="stop_metric",
                value_name="count",
            )
            melted["stop_metric"] = melted["stop_metric"].replace(
                {
                    "total_pit_records": "Total Pit-Lane Records",
                    "measured_stationary_stops": "Measured Stationary Stops",
                }
            )
            race_chart = px.bar(
                melted,
                x="meeting_name",
                y="count",
                color="stop_metric",
                barmode="group",
                title="Pit-Lane Records vs. Stationary Stops by Grand Prix",
                labels={"meeting_name": "Grand Prix", "count": "Count", "stop_metric": "Metric"},
            )
            race_chart.update_xaxes(tickangle=-35)
            st.plotly_chart(race_chart, width="stretch")

    with context_tab:
        st.subheader("Observational Strategy & Weather Comparisons (Season-Wide)")
        st.caption(
            "These season-wide comparisons are observational only and include sample sizes; they do not imply causation."
        )
        try:
            q21 = run_numbered_query(21)
            q25 = run_numbered_query(25)
            q26 = run_numbered_query(26)
        except Exception:
            render_friendly_db_error("Strategy & Weather Context")
            return

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Stop-Count Strategy vs. Average Classified Position (Q21)**")
            st.dataframe(q21, width="stretch", hide_index=True)
        with c2:
            st.markdown("**Wet vs. Dry Races Pit-Stop Comparison (Q25)**")
            st.dataframe(q25, width="stretch", hide_index=True)

        st.markdown("**Pit Stops by Track Temperature Band (Q26)**")
        st.dataframe(q26, width="stretch", hide_index=True)

    render_methodology_footer()


if __name__ == "__main__":
    main()
