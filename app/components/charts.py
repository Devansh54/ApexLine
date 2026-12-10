"""Reusable Plotly chart builders for ApexLine Streamlit pages."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from app.components.ui_helpers import COMPOUND_COLORS, COMPOUND_ORDER, build_team_color_map


def prepare_valid_stints_for_chart(stints_df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Filter valid stint intervals for horizontal strategy rendering and return excluded count."""
    if stints_df.empty:
        return stints_df.copy(), 0

    total = len(stints_df)
    valid_mask = (
        stints_df["is_valid_lap_range"].fillna(False).astype(bool)
        & stints_df["lap_start"].notna()
        & stints_df["lap_end"].notna()
        & (stints_df["lap_end"] >= stints_df["lap_start"])
    )
    valid_df = stints_df.loc[valid_mask].copy()
    if not valid_df.empty:
        valid_df["compound_clean"] = (
            valid_df["compound"].fillna("UNKNOWN").astype(str).str.strip().str.upper()
        )
        valid_df.loc[~valid_df["compound_clean"].isin(COMPOUND_COLORS), "compound_clean"] = "UNKNOWN"
        valid_df["stint_laps"] = (valid_df["lap_end"] - valid_df["lap_start"] + 1).astype(int)
    excluded_count = total - len(valid_df)
    return valid_df, excluded_count


def build_tyre_strategy_chart(
    stints_df: pd.DataFrame,
    classification_df: pd.DataFrame | None = None,
) -> tuple[go.Figure | None, int]:
    """Build a horizontal per-driver tyre strategy chart split into compound-coloured stints."""
    valid_df, excluded_count = prepare_valid_stints_for_chart(stints_df)
    if valid_df.empty:
        return None, excluded_count

    # Order drivers by race classification if available, else driver_number
    if classification_df is not None and not classification_df.empty:
        order_df = classification_df.sort_values(
            ["position", "number_of_laps", "driver_number"],
            ascending=[True, False, True],
            na_position="last",
        )
        driver_order = [
            d for d in order_df["driver_name"].tolist() if d in set(valid_df["driver_name"])
        ]
        # Append any driver in stints missing from classification
        for d in sorted(set(valid_df["driver_name"]) - set(driver_order)):
            driver_order.append(d)
    else:
        driver_order = (
            valid_df[["driver_number", "driver_name"]]
            .drop_duplicates()
            .sort_values("driver_number")["driver_name"]
            .tolist()
        )

    fig = go.Figure()
    compounds_present = [c for c in COMPOUND_ORDER if c in set(valid_df["compound_clean"])]

    for compound in compounds_present:
        subset = valid_df.loc[valid_df["compound_clean"] == compound]
        color = COMPOUND_COLORS[compound]
        text_color = "#111827" if compound in {"HARD", "MEDIUM", "INTERMEDIATE"} else "#FFFFFF"
        fig.add_trace(
            go.Bar(
                name=compound,
                orientation="h",
                y=subset["driver_name"],
                x=subset["stint_laps"],
                base=subset["lap_start"] - 1,
                marker=dict(
                    color=color,
                    line=dict(color="#1F2937", width=1),
                ),
                text=subset["stint_laps"].map(
                    lambda laps: f"{int(laps)}L" if pd.notna(laps) and int(laps) >= 3 else ""
                ),
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color=text_color, size=11),
                customdata=subset[
                    ["stint_number", "lap_start", "lap_end", "tyre_age_at_start", "team_name"]
                ].to_numpy(),
                hovertemplate=(
                    "<b>%{y}</b> (%{customdata[4]})<br>"
                    f"Compound: {compound}<br>"
                    "Stint %{customdata[0]}: Laps %{customdata[1]}–%{customdata[2]} (%{x} laps)<br>"
                    "Tyre age at start: %{customdata[3]} laps"
                    "<extra></extra>"
                ),
            )
        )

    chart_height = max(420, 28 * len(driver_order) + 110)
    fig.update_layout(
        title="Tyre Strategy by Driver (Laps & Compound)",
        barmode="stack",
        height=chart_height,
        xaxis_title="Race Lap",
        yaxis_title="Driver",
        yaxis=dict(categoryorder="array", categoryarray=list(reversed(driver_order))),
        legend_title_text="Tyre Compound",
        margin=dict(l=20, r=20, t=50, b=40),
    )
    return fig, excluded_count


def build_driver_position_chart(history_df: pd.DataFrame) -> go.Figure | None:
    """Build a chronological race-by-race finishing position chart showing team affiliation."""
    if history_df.empty:
        return None
    ordered = history_df.sort_values("round_number").copy()
    classified = ordered.dropna(subset=["position"]).copy()
    if classified.empty:
        return None

    team_colors = build_team_color_map(classified)
    fig = px.line(
        classified,
        x="round_number",
        y="position",
        markers=True,
        color="team_name",
        color_discrete_map=team_colors,
        hover_data=["meeting_name", "team_name", "points", "gap_to_leader_raw"],
        title="Classified Finishing Position Across 2025 Rounds",
        labels={
            "round_number": "Grand Prix Round",
            "position": "Finishing Position",
            "team_name": "Team (at Race)",
        },
    )
    fig.update_yaxes(autorange="reversed", dtick=2, range=[20.5, 0.5])
    fig.update_xaxes(dtick=1)
    fig.update_layout(margin=dict(l=20, r=20, t=50, b=40))
    return fig
