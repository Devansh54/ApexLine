"""Season Dashboard page for ApexLine."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.ui_helpers import (
    build_team_color_map,
    format_decimal,
    render_friendly_db_error,
    render_methodology_footer,
)
from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    st.title("🏆 2025 Formula 1 Season Dashboard")
    st.caption("Season-wide Grand Prix overview, pit-stop summary, and race winners in calendar order.")

    try:
        summary = run_analytics(contracts.get_season_summary)
        winners = run_analytics(contracts.get_season_winners)
    except Exception:
        render_friendly_db_error("Season Dashboard")
        return

    if summary.empty:
        st.warning("No season summary data is available.")
        render_methodology_footer()
        return

    data = summary.iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Grand Prix Races", int(data["total_races"]))
    col2.metric("Unique Winners", int(data["unique_winners"]))
    col3.metric(
        "Stationary Pit Stops",
        int(data["total_stationary_stops"]),
        help="Pit stops with measured stationary box duration (`stop_duration_seconds IS NOT NULL`).",
    )
    col4.metric(
        "Total Pit-Lane Records",
        int(data["total_pit_records"]),
        help="Includes both box stops and Safety Car / penalty pit-lane transits.",
    )

    st.divider()
    st.subheader("Fastest Stationary Pit Stop")
    fastest = data["fastest_stop_seconds"]
    lane_time = data.get("fastest_stop_lane_seconds")
    if pd.notna(fastest):
        k1, k2 = st.columns([1, 2])
        k1.metric("Fastest Box Stop", format_decimal(fastest, 3, " s"))
        holder = data.get("fastest_stop_holder") or "N/A"
        lane_str = format_decimal(lane_time, 3, " s")
        k2.info(f"**Holder:** {holder} | **Pit-Lane Transit:** {lane_str}")
    else:
        st.info("No valid stationary pit stop measurements available.")

    st.divider()
    st.subheader("2025 Grand Prix Winners (Calendar Order)")

    if winners.empty:
        st.info("No race winner records are available.")
    else:
        display_winners = pd.DataFrame(
            {
                "Round": winners["round_number"] if "round_number" in winners.columns else range(1, len(winners) + 1),
                "Grand Prix": winners["meeting_name"],
                "Country": winners["country_name"] if "country_name" in winners.columns else "—",
                "Winner": winners["driver_name"],
                "Team": winners["team_name"],
                "Laps": winners["number_of_laps"] if "number_of_laps" in winners.columns else None,
                "GP Points": winners["points"],
            }
        )
        st.dataframe(display_winners, width="stretch", hide_index=True)

        driver_wins = (
            winners.groupby(["driver_name", "team_name", "team_colour"], dropna=False)
            .size()
            .reset_index(name="wins")
            .sort_values(["wins", "driver_name"], ascending=[False, True])
        )
        chart = px.bar(
            driver_wins,
            x="driver_name",
            y="wins",
            color="team_name",
            color_discrete_map=build_team_color_map(driver_wins),
            title="2025 Grand Prix Wins by Driver",
            labels={"driver_name": "Driver", "wins": "Grand Prix Wins", "team_name": "Team"},
        )
        st.plotly_chart(chart, width="stretch")

    render_methodology_footer()


if __name__ == "__main__":
    main()
