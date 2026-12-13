"""Team Comparison page for ApexLine."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.charts import style_apexline_chart
from app.components.theme import (
    inject_apexline_theme,
    render_constructor_banner_grid,
    render_constructor_spectrum,
    render_section_header,
)
from app.components.ui_helpers import (
    build_team_color_map,
    format_decimal,
    render_friendly_db_error,
    render_methodology_footer,
)
from app.data_access.analytics import run_analytics
from src.analytics import contracts


def main() -> None:
    inject_apexline_theme()
    st.title("Team Comparison")
    st.caption(
        "Compare 2025 constructors across GP points, podiums, top-10 finishes, reliability, and pit-crew efficiency."
    )

    try:
        teams = run_analytics(contracts.get_team_comparison)
    except Exception:
        render_friendly_db_error("Team Comparison")
        return

    if teams.empty:
        st.warning("No team comparison data is available.")
        render_methodology_footer()
        return

    all_team_names = teams["team_name"].tolist()
    selected_teams = st.multiselect(
        "Select Teams to Compare",
        options=all_team_names,
        default=all_team_names,
    )

    if not selected_teams:
        st.info("Select at least one team above to inspect comparisons.")
        render_methodology_footer()
        return

    filtered = teams.loc[teams["team_name"].isin(selected_teams)].copy()
    team_colors = build_team_color_map(filtered)

    render_section_header("2025 Constructor Banners", "Session-attributed GP totals and stationary pit-crew averages")
    render_constructor_spectrum(filtered)
    render_constructor_banner_grid(filtered)

    display_teams = pd.DataFrame(
        {
            "Team": filtered["team_name"],
            "Wins": filtered["wins"],
            "Podiums": filtered["podiums"],
            "Top-10 Finishes": filtered["top_10_finishes"] if "top_10_finishes" in filtered.columns else None,
            "GP Points": filtered["total_gp_points"],
            "DNFs": filtered["dnf_count"],
            "DNS": filtered["dns_count"],
            "DSQ": filtered["dsq_count"],
            "Measured Stops": filtered["measured_stop_count"] if "measured_stop_count" in filtered.columns else None,
            "Avg Stationary Stop (s)": filtered["avg_stop_duration_seconds"].map(
                lambda v: format_decimal(v, 3, missing="N/A")
            ),
            "Avg Pit Lane (s)": filtered["avg_lane_duration_seconds"].map(
                lambda v: format_decimal(v, 3, missing="N/A")
            )
            if "avg_lane_duration_seconds" in filtered.columns
            else "N/A",
        }
    )
    with st.expander("Full Constructor Comparison Matrix (Table View)", expanded=True):
        st.dataframe(display_teams, width="stretch", hide_index=True)

    c1, c2 = st.columns(2)

    with c1:
        render_section_header("Podiums & Top-10 Finishes", "Grand Prix top-3 vs. top-10 classification consistency")
        if "top_10_finishes" in filtered.columns:
            melted_finishes = filtered.melt(
                id_vars=["team_name"],
                value_vars=["podiums", "top_10_finishes"],
                var_name="metric",
                value_name="count",
            )
            melted_finishes["metric"] = melted_finishes["metric"].replace(
                {"podiums": "Podiums (P1–P3)", "top_10_finishes": "Top-10 Finishes"}
            )
            finishes_chart = px.bar(
                melted_finishes,
                x="team_name",
                y="count",
                color="metric",
                barmode="group",
                color_discrete_map={
                    "Podiums (P1–P3)": "#E10600",
                    "Top-10 Finishes": "#38BDF8",
                },
                labels={"team_name": "Team", "count": "Finishes", "metric": "Metric"},
            )
            style_apexline_chart(finishes_chart, title="Podiums vs. Top-10 Finishes (GP Races)")
            finishes_chart.update_xaxes(tickangle=-30)
            st.plotly_chart(finishes_chart, width="stretch")

    with c2:
        render_section_header("Grand Prix Points (Excludes Sprints)", "Constructor colour mapping from verified team palette")
        points_chart = px.bar(
            filtered.sort_values("total_gp_points", ascending=False),
            x="team_name",
            y="total_gp_points",
            color="team_name",
            color_discrete_map=team_colors,
            labels={"team_name": "Team", "total_gp_points": "Grand Prix Points"},
        )
        style_apexline_chart(points_chart, title="Total Grand Prix Race Points by Team")
        points_chart.update_xaxes(tickangle=-30)
        st.plotly_chart(points_chart, width="stretch")

    c3, c4 = st.columns(2)

    with c3:
        render_section_header("Pit Crew Efficiency (Stationary Time)", "Teams missing stationary data are never coerced to zero")
        pit_valid = filtered.dropna(subset=["avg_stop_duration_seconds"]).sort_values(
            "avg_stop_duration_seconds", ascending=True
        )
        if pit_valid.empty:
            st.info("No measured stationary pit-stop averages available for the selected teams.")
        else:
            hover_cols = [c for c in ("measured_stop_count", "avg_lane_duration_seconds") if c in pit_valid.columns]
            pit_chart = px.bar(
                pit_valid,
                x="team_name",
                y="avg_stop_duration_seconds",
                color="team_name",
                color_discrete_map=team_colors,
                hover_data=hover_cols,
                labels={"team_name": "Team", "avg_stop_duration_seconds": "Avg Stationary Stop (s)"},
            )
            style_apexline_chart(pit_chart, title="Average Stationary Stop Duration (seconds)")
            pit_chart.update_xaxes(tickangle=-30)
            st.plotly_chart(pit_chart, width="stretch")

    with c4:
        render_section_header("Reliability (DNF, DNS, DSQ)", "Season Grand Prix non-classification and disqualification counts")
        incidents = filtered.melt(
            id_vars=["team_name"],
            value_vars=["dnf_count", "dns_count", "dsq_count"],
            var_name="incident_type",
            value_name="count",
        )
        incidents["incident_type"] = incidents["incident_type"].replace(
            {"dnf_count": "DNF", "dns_count": "DNS", "dsq_count": "DSQ"}
        )
        incident_chart = px.bar(
            incidents,
            x="team_name",
            y="count",
            color="incident_type",
            barmode="group",
            color_discrete_map={
                "DNF": "#E10600",
                "DNS": "#F59E0B",
                "DSQ": "#94A3B8",
            },
            labels={"team_name": "Team", "count": "Incidents", "incident_type": "Category"},
        )
        style_apexline_chart(incident_chart, title="DNF, DNS, and DSQ Incidents by Team")
        incident_chart.update_xaxes(tickangle=-30)
        st.plotly_chart(incident_chart, width="stretch")

    render_methodology_footer()


if __name__ == "__main__":
    main()
