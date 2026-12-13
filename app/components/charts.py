"""Reusable Plotly chart builders for ApexLine Streamlit pages."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from app.components.ui_helpers import COMPOUND_COLORS, COMPOUND_ORDER, build_team_color_map


def style_apexline_chart(
    fig: go.Figure,
    *,
    title: str | None = None,
    height: int | None = None,
) -> go.Figure:
    """Apply the unified ApexLine dark telemetry theme to any Plotly figure."""
    layout_updates: dict[str, object] = {
        "template": "plotly_dark",
        "paper_bgcolor": "rgba(19, 26, 37, 0.72)",
        "plot_bgcolor": "rgba(8, 10, 15, 0.65)",
        "font": dict(
            family="Segoe UI, Inter, system-ui, -apple-system, sans-serif",
            color="#F5F7FA",
            size=12,
        ),
        "title": dict(
            text=title if title is not None else (fig.layout.title.text or ""),
            font=dict(size=15, color="#F5F7FA"),
            x=0.01,
            xanchor="left",
        ),
        "hoverlabel": dict(
            bgcolor="#1A2230",
            bordercolor="rgba(255, 255, 255, 0.16)",
            font=dict(color="#F5F7FA", size=12),
        ),
        "legend": dict(
            bgcolor="rgba(13, 18, 27, 0.78)",
            bordercolor="rgba(255, 255, 255, 0.08)",
            borderwidth=1,
            font=dict(color="#E2E8F0", size=11),
        ),
        "margin": dict(l=20, r=20, t=54, b=42),
    }
    if height is not None:
        layout_updates["height"] = height
    fig.update_layout(**layout_updates)
    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(255, 255, 255, 0.07)",
        zerolinecolor="rgba(255, 255, 255, 0.12)",
        linecolor="rgba(255, 255, 255, 0.12)",
        tickfont=dict(color="#CBD5E1", size=11),
        title_font=dict(color="#98A2B3", size=12),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(255, 255, 255, 0.07)",
        zerolinecolor="rgba(255, 255, 255, 0.12)",
        linecolor="rgba(255, 255, 255, 0.12)",
        tickfont=dict(color="#CBD5E1", size=11),
        title_font=dict(color="#98A2B3", size=12),
    )
    return fig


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

    chart_height = max(440, 28 * len(driver_order) + 120)
    fig.update_layout(
        barmode="stack",
        xaxis_title="Race Lap",
        yaxis_title="Driver",
        yaxis=dict(categoryorder="array", categoryarray=list(reversed(driver_order))),
        legend_title_text="Compound",
    )
    style_apexline_chart(
        fig,
        title="Tyre Strategy by Driver (Laps & Compound)",
        height=chart_height,
    )
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(13, 18, 27, 0.78)",
            bordercolor="rgba(255, 255, 255, 0.08)",
            borderwidth=1,
        ),
        margin=dict(l=20, r=20, t=72, b=42),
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
    return style_apexline_chart(fig, title="Classified Finishing Position Across 2025 Rounds")
