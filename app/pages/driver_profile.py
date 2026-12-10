"""Driver Profile page for ApexLine."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.charts import build_driver_position_chart
from app.components.ui_helpers import (
    build_driver_avatar_svg,
    build_team_color_map,
    classify_result_status,
    format_decimal,
    get_cached_driver_headshot_bytes,
    render_friendly_db_error,
    render_methodology_footer,
)
from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    st.title("👤 Driver Profile")
    st.caption("Explore 2025 driver KPIs, mid-season team changes, and race-by-race results.")

    try:
        drivers = run_analytics(contracts.get_driver_selector)
    except Exception:
        render_friendly_db_error("Driver Profile")
        return

    if drivers.empty:
        st.warning("No driver records are available.")
        render_methodology_footer()
        return

    driver_options = {
        f"{row.full_name} ({row.name_acronym}) — #{int(row.driver_number)}": int(row.driver_number)
        for row in drivers.itertuples()
    }
    selected_driver = st.selectbox("Select or Search Driver", options=list(driver_options.keys()))
    driver_number = driver_options[selected_driver]
    driver_info = drivers.loc[drivers["driver_number"] == driver_number].iloc[0]

    c1, c2 = st.columns([1, 4])
    with c1:
        raw_url = driver_info.get("headshot_url")
        cleaned_url = str(raw_url).strip() if raw_url is not None and pd.notna(raw_url) else ""
        headshot_bytes = get_cached_driver_headshot_bytes(cleaned_url) if cleaned_url else None
        if headshot_bytes is not None:
            st.image(headshot_bytes, width=130)
        else:
            st.image(
                build_driver_avatar_svg(
                    str(driver_info["full_name"]),
                    driver_info.get("name_acronym"),
                    driver_number,
                ),
                width=130,
            )
            st.caption("Official headshot unavailable; showing driver badge.")
    with c2:
        st.subheader(str(driver_info["full_name"]))
        st.write(f"**Car Number:** #{driver_number} | **Code:** {driver_info['name_acronym']}")

    try:
        kpis = run_analytics(contracts.get_driver_kpis, driver_number=driver_number)
        history = run_analytics(contracts.get_driver_race_history, driver_number=driver_number)
    except Exception:
        render_friendly_db_error("driver statistics")
        return

    if kpis.empty:
        st.warning("No KPI data available for this driver.")
        render_methodology_footer()
        return

    data = kpis.iloc[0]
    st.divider()
    st.subheader("2025 Season Performance")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Grand Prix Wins", int(data["wins"]))
    k2.metric("Podiums", int(data["podiums"]))
    k3.metric("DNFs", int(data["dnfs"]))
    k4.metric("Races Entered", int(data["races_entered"]))

    k5, k6, k7, k8 = st.columns(4)
    k5.metric("DNS", int(data["dns_count"]))
    k6.metric("Disqualifications (DSQ)", int(data["dsq_count"]))
    classified_cnt = int(data["classified_races"]) if pd.notna(data.get("classified_races")) else 0
    avg_pos_str = format_decimal(data["average_classified_position"], 2)
    k7.metric(
        "Avg Classified Position",
        avg_pos_str,
        help=f"Computed over {classified_cnt} classified finishes (excluding DNS, DSQ, and NULL positions).",
    )
    k8.metric("Teams Raced For", int(data["teams_raced_for"]))

    if int(data["teams_raced_for"]) > 1 and not history.empty:
        teams_list = ", ".join(history["team_name"].drop_duplicates().tolist())
        st.info(f"Mid-season team transfer recorded in 2025: **{teams_list}**")

    st.divider()
    st.subheader("Race-by-Race Performance")

    if history.empty:
        st.info("No race history available for this driver.")
    else:
        ordered = history.sort_values("round_number").copy()
        display_hist = pd.DataFrame(
            {
                "Round": ordered["round_number"] if "round_number" in ordered.columns else range(1, len(ordered) + 1),
                "Grand Prix": ordered["meeting_name"],
                "Team (at Race)": ordered["team_name"],
                "Result": ordered.apply(classify_result_status, axis=1),
                "Laps": ordered["number_of_laps"],
                "Gap": ordered["gap_to_leader_raw"].fillna("—") if "gap_to_leader_raw" in ordered.columns else "—",
                "GP Points": ordered["points"].fillna(0.0),
            }
        )
        st.dataframe(display_hist, width="stretch", hide_index=True)

        pos_fig = build_driver_position_chart(ordered)
        if pos_fig is not None:
            st.plotly_chart(pos_fig, width="stretch")
        else:
            st.info("No classified finishes available to plot a position trend.")

        points_fig = px.bar(
            ordered,
            x="meeting_name",
            y="points",
            color="team_name",
            color_discrete_map=build_team_color_map(ordered),
            title="Grand Prix Points Scored by Round",
            labels={"meeting_name": "Grand Prix", "points": "GP Points", "team_name": "Team (at Race)"},
        )
        points_fig.update_xaxes(tickangle=-35, categoryorder="array", categoryarray=ordered["meeting_name"].tolist())
        st.plotly_chart(points_fig, width="stretch")

    render_methodology_footer()


if __name__ == "__main__":
    main()
