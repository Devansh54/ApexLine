"""Season Dashboard page for ApexLine."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.charts import style_apexline_chart
from app.components.theme import (
    bytes_or_svg_to_img_tag,
    inject_apexline_theme,
    render_season_hero,
    render_section_header,
    render_spotlight_grid,
    render_winners_card_grid,
)
from app.components.ui_helpers import (
    build_driver_avatar_svg,
    build_team_color_map,
    format_decimal,
    get_cached_driver_headshot_bytes,
    normalize_hex_color,
    render_friendly_db_error,
    render_methodology_footer,
)
from app.data_access.analytics import run_analytics
from src.analytics import contracts


def _build_season_spotlight(
    summary_row: pd.Series,
    winners_df: pd.DataFrame,
    teams_df: pd.DataFrame,
    drivers_df: pd.DataFrame,
) -> list[dict[str, str]]:
    """Compute the three dynamic Season Spotlight cards strictly from analytics outputs."""
    cards: list[dict[str, str]] = []

    # 1. Driver with the most Grand Prix wins
    if not winners_df.empty:
        win_counts = (
            winners_df.groupby(["driver_number", "driver_name", "team_name", "team_colour"], dropna=False)
            .size()
            .reset_index(name="wins")
            .sort_values(["wins", "driver_number"], ascending=[False, True])
        )
        top_wins = int(win_counts.iloc[0]["wins"])
        leaders = win_counts.loc[win_counts["wins"] == top_wins]
        lead = leaders.iloc[0]
        lead_num = int(lead["driver_number"])
        lead_name = str(lead["driver_name"])
        lead_team = str(lead["team_name"])
        lead_color = normalize_hex_color(lead.get("team_colour"))

        headshot_url = ""
        acronym = None
        if not drivers_df.empty and "driver_number" in drivers_df.columns:
            matched = drivers_df.loc[drivers_df["driver_number"] == lead_num]
            if not matched.empty:
                raw_url = matched.iloc[0].get("headshot_url")
                headshot_url = str(raw_url).strip() if raw_url is not None and pd.notna(raw_url) else ""
                acronym = matched.iloc[0].get("name_acronym")

        img_bytes = get_cached_driver_headshot_bytes(headshot_url) if headshot_url else None
        avatar_html = bytes_or_svg_to_img_tag(
            image_bytes=img_bytes,
            svg_markup=build_driver_avatar_svg(lead_name, acronym, lead_num),
            alt_text=f"{lead_name} portrait",
        )
        title_display = " · ".join(str(n) for n in leaders["driver_name"].tolist())
        cards.append(
            {
                "tag": "Season Wins Leader (Drivers)",
                "title": title_display,
                "value": f"{top_wins} Wins",
                "meta": f"#{lead_num} · {lead_team}",
                "accent": lead_color,
                "avatar_html": avatar_html,
            }
        )

    # 2. Constructor with the most Grand Prix points
    if not teams_df.empty:
        top_team = teams_df.sort_values(
            ["total_gp_points", "wins", "podiums"], ascending=[False, False, False]
        ).iloc[0]
        team_pts = float(top_team.get("total_gp_points", 0.0) or 0.0)
        team_wins = int(top_team.get("wins", 0) or 0)
        team_podiums = int(top_team.get("podiums", 0) or 0)
        cards.append(
            {
                "tag": "GP Points Leader (Constructors)",
                "title": str(top_team["team_name"]),
                "value": f"{team_pts:.0f} Pts",
                "meta": f"{team_wins} wins · {team_podiums} podiums (GP races only)",
                "accent": normalize_hex_color(top_team.get("team_colour")),
            }
        )

    # 3. Fastest measured stationary pit stop
    fastest = summary_row.get("fastest_stop_seconds")
    lane_time = summary_row.get("fastest_stop_lane_seconds")
    holder = str(summary_row.get("fastest_stop_holder") or "N/A")
    cards.append(
        {
            "tag": "Fastest Stationary Pit Stop",
            "title": holder,
            "value": format_decimal(fastest, 3, " s"),
            "meta": f"Pit-lane transit: {format_decimal(lane_time, 3, ' s')} (measured separately)",
            "accent": "#E10600",
        }
    )

    return cards


def main() -> None:
    inject_apexline_theme()
    st.title("2025 Formula 1 Season Dashboard")
    st.caption("Season-wide Grand Prix overview, pit-stop telemetry, and calendar winners.")

    try:
        summary = run_analytics(contracts.get_season_summary)
        winners = run_analytics(contracts.get_season_winners)
        teams = run_analytics(contracts.get_team_comparison)
        drivers = run_analytics(contracts.get_driver_selector)
    except Exception:
        render_friendly_db_error("Season Dashboard")
        return

    if summary.empty:
        st.warning("No season summary data is available.")
        render_methodology_footer()
        return

    data = summary.iloc[0]
    total_races = int(data["total_races"])
    unique_winners = int(data["unique_winners"])
    total_stationary = int(data["total_stationary_stops"])
    total_pit_records = int(data["total_pit_records"])
    fastest = data["fastest_stop_seconds"]
    lane_time = data.get("fastest_stop_lane_seconds")

    render_season_hero(
        total_races=total_races,
        unique_winners=unique_winners,
        total_stationary=total_stationary,
        fastest_stop_str=format_decimal(fastest, 3, " s"),
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Grand Prix Races", total_races)
    col2.metric("Unique Winners", unique_winners)
    col3.metric(
        "Stationary Pit Stops",
        total_stationary,
        help="Pit stops with measured stationary box duration (`stop_duration_seconds IS NOT NULL`).",
    )
    col4.metric(
        "Total Pit-Lane Records",
        total_pit_records,
        help="Includes both box stops and Safety Car / penalty pit-lane transits.",
    )

    render_section_header("Fastest Stationary Pit Stop", "Box time ranked strictly over non-null stops > 0 s")
    if pd.notna(fastest):
        k1, k2 = st.columns([1, 2])
        k1.metric("Fastest Box Stop", format_decimal(fastest, 3, " s"))
        holder = data.get("fastest_stop_holder") or "N/A"
        lane_str = format_decimal(lane_time, 3, " s")
        k2.info(f"**Holder:** {holder} | **Pit-Lane Transit:** {lane_str}")
    else:
        st.info("No valid stationary pit stop measurements available.")

    if not winners.empty or not teams.empty:
        render_section_header("Season Spotlight", "Leaders calculated directly from verified 2025 Grand Prix data")
        render_spotlight_grid(_build_season_spotlight(data, winners, teams, drivers))

    render_section_header("2025 Grand Prix Winners", "Chronological round-by-round winners across the completed season")

    if winners.empty:
        st.info("No race winner records are available.")
    else:
        render_winners_card_grid(winners)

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
        with st.expander("Full Calendar Winners Ledger (Table View)", expanded=False):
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
            labels={"driver_name": "Driver", "wins": "Grand Prix Wins", "team_name": "Team"},
        )
        style_apexline_chart(chart, title="2025 Grand Prix Wins by Driver")
        st.plotly_chart(chart, width="stretch")

    render_methodology_footer()


if __name__ == "__main__":
    main()
