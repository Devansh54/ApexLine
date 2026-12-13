"""Pit Wall Leaderboards and Strategy/Weather Context page for ApexLine."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from app.components.charts import style_apexline_chart
from app.components.theme import (
    inject_apexline_theme,
    render_page_banner,
    render_pit_wall_top3_strip,
    render_section_header,
)
from app.components.ui_helpers import (
    COMPOUND_COLORS,
    build_team_color_map,
    format_decimal,
    format_fastest_stops_table,
    format_longest_stints_table,
    format_pit_stops_by_race_table,
    format_strategy_comparison_table,
    format_temp_band_pit_table,
    format_weather_condition_pit_table,
    render_friendly_db_error,
    render_methodology_footer,
)
from app.data_access.analytics import run_analytics, run_numbered_query
from src.analytics import contracts


def main() -> None:
    inject_apexline_theme()
    st.title("Pit Wall Leaderboards")
    st.caption(
        "Filter fastest stationary stops, longest valid tyre stints, pit activity by race, and observational strategy/weather trends."
    )
    render_page_banner(
        "TELEMETRY & TIMING CENTRE",
        "THE PIT WALL",
        "Precision. Strategy. Performance.",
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
        render_section_header("Fastest Stationary Pit Stops", "Ranked strictly on measured stationary box time > 0 s")
        if fastest_stops.empty:
            st.info("No stationary pit-stop records match the selected filters.")
        else:
            disp_fast = fastest_stops.copy()
            disp_fast.insert(0, "Rank", range(1, len(disp_fast) + 1))
            render_pit_wall_top3_strip(disp_fast, mode="stops")
            st.dataframe(format_fastest_stops_table(disp_fast), width="stretch", hide_index=True)
            chart = px.bar(
                disp_fast.sort_values("stop_duration_seconds", ascending=True),
                x="stop_duration_seconds",
                y="driver_name",
                orientation="h",
                color="team_name",
                color_discrete_map=build_team_color_map(disp_fast),
                hover_data=["meeting_name", "lap_number", "lane_duration_seconds"],
                labels={
                    "driver_name": "Driver",
                    "stop_duration_seconds": "Stationary Stop (seconds)",
                    "team_name": "Team",
                },
            )
            style_apexline_chart(chart, title="Fastest Stationary Box Times (seconds)")
            chart.update_yaxes(autorange="reversed")
            st.plotly_chart(chart, width="stretch")

    with stint_tab:
        render_section_header("Longest Valid Tyre Stints", "Calculated strictly over valid lap-range records")
        if longest_stints.empty:
            st.info("No valid tyre stints match the selected filters.")
        else:
            disp_stint = longest_stints.copy()
            disp_stint.insert(0, "Rank", range(1, len(disp_stint) + 1))
            render_pit_wall_top3_strip(disp_stint, mode="stints")
            st.dataframe(format_longest_stints_table(disp_stint), width="stretch", hide_index=True)
            chart = px.bar(
                disp_stint.sort_values("stint_laps", ascending=False),
                x="stint_laps",
                y="driver_name",
                orientation="h",
                color="compound",
                color_discrete_map=COMPOUND_COLORS,
                hover_data=["meeting_name", "team_name", "lap_start", "lap_end"],
                labels={"driver_name": "Driver", "stint_laps": "Stint Length (laps)", "compound": "Compound"},
            )
            style_apexline_chart(chart, title="Longest Valid Tyre Stints (laps)")
            chart.update_yaxes(autorange="reversed")
            st.plotly_chart(chart, width="stretch")

    with race_tab:
        render_section_header("Pit Stop Activity by Grand Prix", "Pit-lane transits vs. measured stationary stops")
        if pit_stops_per_race.empty:
            st.info("No race pit-stop totals match the selected filters.")
        else:
            st.dataframe(format_pit_stops_by_race_table(pit_stops_per_race), width="stretch", hide_index=True)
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
                color_discrete_map={
                    "Total Pit-Lane Records": "#38BDF8",
                    "Measured Stationary Stops": "#E10600",
                },
                labels={"meeting_name": "Grand Prix", "count": "Count", "stop_metric": "Metric"},
            )
            style_apexline_chart(race_chart, title="Pit-Lane Records vs. Stationary Stops by Grand Prix")
            race_chart.update_xaxes(tickangle=-35)
            st.plotly_chart(race_chart, width="stretch")

    with context_tab:
        render_section_header(
            "Observational Strategy & Weather Comparisons (Season-Wide)",
            "All tables include exact sample counts and do not imply causal performance effects",
        )
        try:
            q21 = run_numbered_query(21)
            q25 = run_numbered_query(25)
            q26 = run_numbered_query(26)
        except Exception:
            render_friendly_db_error("Strategy & Weather Context")
            return

        st.markdown("**Stop-Count Strategy vs. Average Classified Position (Q21)**")
        st.dataframe(format_strategy_comparison_table(q21), width="stretch", hide_index=True)
        st.caption("Stationary pit stops only (`stop_duration_seconds IS NOT NULL`); observational, not causal.")

        st.markdown("**Wet vs. Dry Races Pit-Stop Comparison (Q25)**")
        st.dataframe(format_weather_condition_pit_table(q25), width="stretch", hide_index=True)
        st.caption("Race sample sizes `n` reflect wet vs. dry Grand Prix classification (`had_rain` boolean).")

        st.markdown("**Pit Stops by Track Temperature Band (Q26)**")
        st.dataframe(format_temp_band_pit_table(q26), width="stretch", hide_index=True)
        st.caption("Bands group Grand Prix sessions by average track temperature (°C); sample counts vary by band.")

    render_methodology_footer()


if __name__ == "__main__":
    main()
