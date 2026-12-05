"""ApexLine - F1 Pit Wall Analytics Dashboard."""

from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

# Ensure the project root is importable when Streamlit runs this file.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.contracts import (
    get_season_summary,
    get_season_winners,
    get_race_selector,
    get_race_classification,
    get_race_pit_stops,
    get_race_weather,
    get_race_tyre_stints,
    get_driver_selector,
    get_driver_kpis,
    get_driver_race_history,
    get_team_comparison,
    get_fastest_stationary_stops,
    get_longest_valid_stints,
    get_pit_stops_per_race,
)

st.set_page_config(
    page_title="ApexLine | F1 Pit Wall Analytics",
    page_icon="🏎️",
    layout="wide",
)

st.markdown("""
<style>
    .stApp { background-color: #10131b; }
    [data-testid="stMetric"] {
        background: #1b2230;
        padding: 16px;
        border-radius: 10px;
        border: 1px solid #30394b;
    }
    h1, h2, h3 { color: #f2f4f8; }
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)


def show_table(data, message="No records found."):
    if data is None or data.empty:
        st.info(message)
    else:
        st.dataframe(data, use_container_width=True, hide_index=True)


def show_chart(data, chart_function, message="No chart data available."):
    if data is None or data.empty:
        st.info(message)
    else:
        st.plotly_chart(
            chart_function(data),
            use_container_width=True,
        )


st.title("🏎️ ApexLine")
st.subheader("F1 Pit Wall Analytics | 2025 Season")
st.caption("Data-driven Formula 1 race, driver, team, pit-stop and tyre strategy analysis.")

st.sidebar.title("🏁 Navigation")
section = st.sidebar.radio(
    "Select Dashboard",
    [
        "Season Dashboard",
        "Race Explorer",
        "Driver Profile",
        "Team Comparison",
        "Pit Wall Leaderboards",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Data source: PostgreSQL analytics layer")
st.sidebar.caption("Season: 2025")

try:

    # --------------------------------------------------
    # 1. SEASON DASHBOARD
    # --------------------------------------------------
    if section == "Season Dashboard":
        st.header("2025 Season Overview")

        summary = get_season_summary(2025)

        if summary.empty:
            st.warning("Season summary is not available.")
        else:
            row = summary.iloc[0]

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Grand Prix Races", int(row["total_races"] or 0))
            c2.metric("Unique Winners", int(row["unique_winners"] or 0))
            c3.metric("Stationary Pit Stops", int(row["total_stationary_stops"] or 0))
            c4.metric("Total Pit Records", int(row["total_pit_records"] or 0))

            st.divider()
            st.subheader("Fastest Stationary Pit Stop")

            left, right = st.columns(2)
            left.metric(
                "Fastest Stop",
                f'{row["fastest_stop_seconds"]:.3f} sec'
                if pd.notna(row["fastest_stop_seconds"])
                else "N/A",
            )
            right.write(row["fastest_stop_holder"] or "No holder available")

        st.divider()
        st.subheader("Grand Prix Winners")
        winners = get_season_winners(2025)
        show_table(
            winners[
                ["meeting_name", "driver_name", "team_name", "points"]
            ] if not winners.empty else winners
        )

        if not winners.empty:
            show_chart(
                winners,
                lambda df: px.bar(
                    df,
                    x="meeting_name",
                    y="points",
                    color="team_name",
                    hover_data=["driver_name"],
                    title="Winner Points by Grand Prix",
                    labels={"meeting_name": "Grand Prix", "points": "Points"},
                ),
            )

    # --------------------------------------------------
    # 2. RACE EXPLORER
    # --------------------------------------------------
    elif section == "Race Explorer":
        st.header("Race Explorer")

        races = get_race_selector(2025)

        if races.empty:
            st.warning("No Grand Prix races found.")
        else:
            race_options = {
                f'{r.meeting_name} | {r.country_name}': int(r.session_key)
                for r in races.itertuples()
            }

            selected_race = st.selectbox(
                "Select Grand Prix",
                list(race_options.keys()),
            )
            session_key = race_options[selected_race]

            classification = get_race_classification(session_key)
            pits = get_race_pit_stops(session_key)
            weather = get_race_weather(session_key)
            stints = get_race_tyre_stints(session_key)

            st.subheader("Race Classification")
            columns = [
                "position", "driver_name", "team_name",
                "number_of_laps", "points", "dnf", "dns", "dsq"
            ]
            show_table(
                classification[[c for c in columns if c in classification.columns]]
                if not classification.empty else classification
            )

            st.divider()
            st.subheader("Pit Stop Analysis")
            show_table(pits)

            if not pits.empty and "stop_duration_seconds" in pits.columns:
                measured = pits.dropna(subset=["stop_duration_seconds"])
                show_chart(
                    measured,
                    lambda df: px.scatter(
                        df,
                        x="lap_number",
                        y="stop_duration_seconds",
                        color="team_name",
                        hover_name="driver_name",
                        title="Pit Stop Duration by Lap",
                        labels={
                            "lap_number": "Lap",
                            "stop_duration_seconds": "Stop Duration (seconds)",
                        },
                    ),
                )

            st.divider()
            st.subheader("Race Weather")
            if not weather.empty:
                w = weather.iloc[0]
                a, b, c, d = st.columns(4)
                a.metric("Average Air Temp", f'{w["avg_air_temp"]:.1f} °C' if pd.notna(w["avg_air_temp"]) else "N/A")
                b.metric("Average Track Temp", f'{w["avg_track_temp"]:.1f} °C' if pd.notna(w["avg_track_temp"]) else "N/A")
                c.metric("Maximum Track Temp", f'{w["max_track_temp"]:.1f} °C' if pd.notna(w["max_track_temp"]) else "N/A")
                d.metric("Rain Recorded", "Yes" if w["had_rain"] else "No")
            else:
                st.info("Weather data is unavailable for this race.")

            st.divider()
            st.subheader("Tyre Stint Strategy")
            if not stints.empty:
                valid = stints[
                    stints["is_valid_lap_range"].eq(True)
                    & stints["stint_laps"].notna()
                ].copy()

                show_chart(
                    valid,
                    lambda df: px.bar(
                        df,
                        x="stint_laps",
                        y="driver_name",
                        color="compound",
                        orientation="h",
                        hover_data=["stint_number", "lap_start", "lap_end"],
                        title="Valid Tyre Stint Lengths",
                        labels={
                            "stint_laps": "Stint Length (laps)",
                            "driver_name": "Driver",
                        },
                    ),
                )
            else:
                st.info("No tyre stint data available.")

    # --------------------------------------------------
    # 3. DRIVER PROFILE
    # --------------------------------------------------
    elif section == "Driver Profile":
        st.header("Driver Performance Profile")

        drivers = get_driver_selector()

        if drivers.empty:
            st.warning("No drivers found.")
        else:
            driver_options = {
                f"{r.full_name} (#{r.driver_number})": int(r.driver_number)
                for r in drivers.itertuples()
            }

            selected_driver = st.selectbox(
                "Select Driver",
                list(driver_options.keys()),
            )
            driver_number = driver_options[selected_driver]

            kpis = get_driver_kpis(driver_number, 2025)
            history = get_driver_race_history(driver_number, 2025)

            if not kpis.empty:
                k = kpis.iloc[0]
                a, b, c, d, e = st.columns(5)
                a.metric("Wins", int(k["wins"] or 0))
                b.metric("Podiums", int(k["podiums"] or 0))
                c.metric("DNFs", int(k["dnfs"] or 0))
                d.metric("Races Entered", int(k["races_entered"] or 0))
                d2 = k["average_classified_position"]
                e.metric("Average Position", f"{d2:.2f}" if pd.notna(d2) else "N/A")

            st.divider()
            st.subheader("Race-by-Race History")
            show_table(history)

            if not history.empty:
                chart_data = history.dropna(subset=["position"])
                show_chart(
                    chart_data,
                    lambda df: px.line(
                        df,
                        x="meeting_name",
                        y="position",
                        markers=True,
                        title="Driver Finishing Position",
                        labels={
                            "meeting_name": "Grand Prix",
                            "position": "Finishing Position",
                        },
                    ).update_yaxes(autorange="reversed"),
                )

    # --------------------------------------------------
    # 4. TEAM COMPARISON
    # --------------------------------------------------
    elif section == "Team Comparison":
        st.header("Constructor / Team Comparison")

        teams = get_team_comparison(2025)
        show_table(teams)

        if not teams.empty:
            metric = st.selectbox(
                "Compare Teams By",
                [
                    "total_gp_points",
                    "podiums",
                    "top_10_finishes",
                    "dnf_count",
                    "avg_stop_duration_seconds",
                ],
                format_func=lambda x: {
                    "total_gp_points": "Total GP Points",
                    "podiums": "Podiums",
                    "top_10_finishes": "Top-10 Finishes",
                    "dnf_count": "DNF Count",
                    "avg_stop_duration_seconds": "Average Pit Stop Duration",
                }[x],
            )

            chart_data = teams.dropna(subset=[metric])
            show_chart(
                chart_data,
                lambda df: px.bar(
                    df.sort_values(metric, ascending=(metric == "avg_stop_duration_seconds")),
                    x="team_name",
                    y=metric,
                    color="team_name",
                    title=f"Team Comparison: {metric.replace('_', ' ').title()}",
                    labels={"team_name": "Team", metric: metric.replace("_", " ").title()},
                ),
            )

    # --------------------------------------------------
    # 5. PIT WALL LEADERBOARDS
    # --------------------------------------------------
    elif section == "Pit Wall Leaderboards":
        st.header("Pit Wall Leaderboards")

        drivers = get_driver_selector()
        teams = get_team_comparison(2025)

        driver_map = {
            "All Drivers": None,
            **{
                f"{r.full_name} (#{r.driver_number})": int(r.driver_number)
                for r in drivers.itertuples()
            },
        }
        team_map = {
            "All Teams": None,
            **{
                str(name): str(name)
                for name in teams["team_name"].dropna().tolist()
            },
        }

        a, b = st.columns(2)
        driver_label = a.selectbox("Driver Filter", list(driver_map.keys()))
        team_label = b.selectbox("Team Filter", list(team_map.keys()))

        driver_filter = driver_map[driver_label]
        team_filter = team_map[team_label]

        st.divider()
        st.subheader("Fastest Stationary Pit Stops")
        fastest = get_fastest_stationary_stops(
            limit=10,
            driver_number=driver_filter,
            team_name=team_filter,
        )
        show_table(fastest)

        st.divider()
        st.subheader("Longest Valid Tyre Stints")
        compounds = ["All Compounds", "SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"]
        compound_label = st.selectbox("Tyre Compound", compounds)
        compound_filter = None if compound_label == "All Compounds" else compound_label

        longest = get_longest_valid_stints(
            limit=10,
            driver_number=driver_filter,
            team_name=team_filter,
            compound=compound_filter,
        )
        show_table(longest)

        st.divider()
        st.subheader("Grand Prix Pit Stop Counts")
        pit_counts = get_pit_stops_per_race(
            limit=10,
            driver_number=driver_filter,
            team_name=team_filter,
        )
        show_table(pit_counts)

        if not pit_counts.empty:
            show_chart(
                pit_counts,
                lambda df: px.bar(
                    df,
                    x="meeting_name",
                    y="total_pit_records",
                    title="Pit Stop Records by Grand Prix",
                    labels={
                        "meeting_name": "Grand Prix",
                        "total_pit_records": "Pit Stop Records",
                    },
                ),
            )

except Exception as error:
    st.error("The dashboard encountered an error.")
    st.exception(error)
    st.info(
        "Check that PostgreSQL is running and that the project .env "
        "configuration is correct."
    )

st.sidebar.divider()
st.sidebar.caption("ApexLine | F1 Pit Wall Analytics")
st.sidebar.caption("Built with Streamlit, Plotly and PostgreSQL")
