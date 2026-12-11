"""Central dark motorsport design system and HTML/SVG helpers for ApexLine."""

from __future__ import annotations

import base64
import html
from typing import Any

import pandas as pd
import streamlit as st

from app.components.ui_helpers import normalize_hex_color


APEXLINE_BG = "#080A0F"
APEXLINE_PANEL = "#0D121B"
APEXLINE_CARD = "#131A25"
APEXLINE_ELEVATED = "#1A2230"
APEXLINE_RED = "#E10600"
APEXLINE_TEXT = "#F5F7FA"
APEXLINE_MUTED = "#98A2B3"
APEXLINE_BORDER = "rgba(255, 255, 255, 0.09)"
APEXLINE_GREEN = "#22C55E"
APEXLINE_AMBER = "#F59E0B"

APEXLINE_MARK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 32" width="32" height="24" aria-hidden="true">'
    '<path d="M2 27L13 5H21L11 27H2Z" fill="#E10600"/>'
    '<path d="M16 27L24 10H31L23 27H16Z" fill="#F5F7FA"/>'
    '<path d="M26 27L31 17H38L33 27H26Z" fill="#E10600" fill-opacity="0.72"/>'
    "</svg>"
)

_COMPOUND_BADGE_MAP: dict[str, tuple[str, str, str]] = {
    "SOFT": ("#E80020", "#FFFFFF", "S"),
    "MEDIUM": ("#F5C518", "#111827", "M"),
    "HARD": ("#D1D5DB", "#111827", "H"),
    "INTERMEDIATE": ("#39B54A", "#111827", "I"),
    "WET": ("#0072CE", "#FFFFFF", "W"),
    "UNKNOWN": ("#6B7280", "#FFFFFF", "?"),
}

_THEME_CSS = """
<style>
:root {
    --ax-bg: #080A0F;
    --ax-panel: #0D121B;
    --ax-card: #131A25;
    --ax-elevated: #1A2230;
    --ax-red: #E10600;
    --ax-text: #F5F7FA;
    --ax-muted: #98A2B3;
    --ax-border: rgba(255, 255, 255, 0.09);
    --ax-green: #22C55E;
    --ax-amber: #F59E0B;
}

html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--ax-bg) !important;
    background-image:
        radial-gradient(ellipse 80% 42% at 14% -4%, rgba(225, 6, 0, 0.14), transparent 62%),
        radial-gradient(ellipse 65% 38% at 92% 6%, rgba(56, 189, 248, 0.06), transparent 60%) !important;
    color: var(--ax-text) !important;
    font-family: "Segoe UI", "Inter", system-ui, -apple-system, BlinkMacSystemFont, sans-serif !important;
}

[data-testid="stHeader"] {
    background: rgba(8, 10, 15, 0.72) !important;
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--ax-border);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1380px;
    padding-top: 1.4rem !important;
    padding-bottom: 3rem !important;
}

h1, [data-testid="stHeading"] h1 {
    font-size: clamp(1.65rem, 2.4vw, 2.3rem) !important;
    font-weight: 800 !important;
    letter-spacing: -0.025em !important;
    color: var(--ax-text) !important;
    margin-bottom: 0.25rem !important;
}

h2, h3, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 {
    font-weight: 700 !important;
    letter-spacing: -0.015em !important;
    color: var(--ax-text) !important;
}

/* Sidebar Control-Room Rail */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D121B 0%, #090C13 100%) !important;
    border-right: 1px solid var(--ax-border) !important;
}

[data-testid="stSidebarNavSectionHeader"] {
    color: var(--ax-muted) !important;
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    margin-top: 0.45rem !important;
}

[data-testid="stSidebarNavLink"] {
    border-radius: 10px !important;
    margin: 0.12rem 0.45rem !important;
    padding: 0.46rem 0.75rem !important;
    border: 1px solid transparent !important;
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

[data-testid="stSidebarNavLink"]:hover {
    background: rgba(255, 255, 255, 0.04) !important;
    border-color: rgba(255, 255, 255, 0.08) !important;
}

[data-testid="stSidebarNavLink"][aria-current="page"] {
    background: linear-gradient(90deg, rgba(225, 6, 0, 0.18), rgba(26, 34, 48, 0.9)) !important;
    border: 1px solid rgba(225, 6, 0, 0.42) !important;
    box-shadow: inset 3px 0 0 var(--ax-red);
}

.ax-sidebar-descriptor {
    padding: 0.55rem 0.8rem;
    margin: 0.15rem 0 0.55rem;
    border-radius: 10px;
    background: rgba(26, 34, 48, 0.62);
    border: 1px solid var(--ax-border);
    border-left: 3px solid var(--ax-red);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--ax-muted);
}

/* Telemetry Metrics */
[data-testid="stMetric"] {
    background: linear-gradient(180deg, rgba(26, 34, 48, 0.78) 0%, rgba(19, 26, 37, 0.92) 100%) !important;
    border: 1px solid var(--ax-border) !important;
    border-top: 2px solid rgba(225, 6, 0, 0.7) !important;
    border-radius: 14px !important;
    padding: 0.9rem 1.05rem !important;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28);
    backdrop-filter: blur(8px);
}

[data-testid="stMetricLabel"] {
    color: var(--ax-muted) !important;
    font-size: 0.71rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    white-space: normal !important;
    overflow: visible !important;
    word-break: normal !important;
    overflow-wrap: normal !important;
}

[data-testid="stMetricLabel"] > div,
[data-testid="stMetricLabel"] p {
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
    word-break: normal !important;
}

[data-testid="stMetricValue"] {
    color: var(--ax-text) !important;
    font-size: clamp(1.05rem, 1.38vw, 1.52rem) !important;
    font-weight: 800 !important;
    font-variant-numeric: tabular-nums !important;
    letter-spacing: -0.015em !important;
    line-height: 1.22 !important;
    white-space: normal !important;
    overflow: visible !important;
}

[data-testid="stMetricValue"] > div,
[data-testid="stMetricValue"] * {
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
    word-break: normal !important;
}

/* Tabs & DataFrames */
[data-testid="stTabs"] [role="tablist"] {
    gap: 0.35rem;
    background: var(--ax-panel);
    border: 1px solid var(--ax-border);
    border-radius: 12px;
    padding: 0.35rem;
    margin-bottom: 0.75rem;
    flex-wrap: wrap;
}

[data-testid="stTabs"] [role="tab"] {
    border-radius: 9px !important;
    padding: 0.45rem 0.9rem !important;
    color: var(--ax-muted) !important;
    font-weight: 600 !important;
    border: none !important;
}

[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: var(--ax-elevated) !important;
    color: var(--ax-text) !important;
    box-shadow: inset 0 -2px 0 var(--ax-red) !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--ax-border) !important;
    border-radius: 14px !important;
    overflow: hidden !important;
    background: var(--ax-card) !important;
}

[data-testid="stAlert"] {
    border-radius: 12px !important;
    border: 1px solid var(--ax-border) !important;
    backdrop-filter: blur(6px);
}

[data-testid="stSidebar"] .stButton > button {
    background: var(--ax-elevated) !important;
    color: var(--ax-text) !important;
    border: 1px solid var(--ax-border) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    border-color: rgba(225, 6, 0, 0.65) !important;
    background: rgba(225, 6, 0, 0.14) !important;
}

hr {
    border-color: var(--ax-border) !important;
    margin: 1.2rem 0 !important;
}

/* Custom Control-Room Panels */
.ax-overline {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--ax-red);
    margin-bottom: 0.4rem;
}

.ax-overline::before {
    content: "";
    width: 18px;
    height: 2px;
    background: var(--ax-red);
    display: inline-block;
}

.ax-section-header {
    margin: 1.1rem 0 0.65rem;
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 0.75rem;
    flex-wrap: wrap;
}

.ax-section-title {
    font-size: 1.08rem;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--ax-text);
}

.ax-section-sub {
    font-size: 0.84rem;
    color: var(--ax-muted);
}

.ax-hero {
    position: relative;
    overflow: hidden;
    border-radius: 18px;
    border: 1px solid rgba(255, 255, 255, 0.11);
    background:
        radial-gradient(circle at 86% 24%, rgba(225, 6, 0, 0.28), transparent 46%),
        radial-gradient(circle at 12% 88%, rgba(59, 130, 246, 0.12), transparent 45%),
        linear-gradient(128deg, #0D121B 0%, #131A25 56%, #0B0F17 100%);
    padding: 1.75rem 1.9rem;
    margin: 0.45rem 0 1.1rem;
    box-shadow: 0 22px 48px rgba(0, 0, 0, 0.45);
}

.ax-hero-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.55fr) minmax(240px, 0.95fr);
    gap: 1.4rem;
    align-items: center;
}

.ax-hero-headline {
    font-size: clamp(1.85rem, 3.6vw, 3.05rem);
    font-weight: 900;
    letter-spacing: -0.03em;
    line-height: 1.03;
    color: var(--ax-text);
    text-transform: uppercase;
    margin: 0.2rem 0 0.6rem;
}

.ax-hero-sub {
    font-size: 0.98rem;
    color: #CBD5E1;
    max-width: 58ch;
    line-height: 1.5;
    margin: 0 0 0.95rem;
}

.ax-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.48rem;
}

.ax-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.36rem;
    padding: 0.32rem 0.68rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #E2E8F0;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}

.ax-chip-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
}

.ax-hero-visual {
    background: rgba(8, 10, 15, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 14px;
    padding: 0.95rem 1.05rem;
    backdrop-filter: blur(8px);
}

.ax-spotlight-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.95rem;
    margin: 0.5rem 0 1.2rem;
}

.ax-card {
    background: linear-gradient(180deg, rgba(26, 34, 48, 0.76) 0%, rgba(19, 26, 37, 0.94) 100%);
    border: 1px solid var(--ax-border);
    border-radius: 16px;
    padding: 1.1rem 1.15rem;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.3);
    position: relative;
    overflow: hidden;
}

.ax-card-tag {
    font-size: 0.69rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--ax-muted);
    margin-bottom: 0.45rem;
}

.ax-card-main {
    font-size: 1.15rem;
    font-weight: 800;
    color: var(--ax-text);
    line-height: 1.22;
}

.ax-card-value {
    font-size: 1.72rem;
    font-weight: 900;
    font-variant-numeric: tabular-nums;
    color: var(--ax-text);
    line-height: 1.1;
    margin: 0.3rem 0 0.22rem;
}

.ax-card-meta {
    font-size: 0.82rem;
    color: var(--ax-muted);
}

.ax-winners-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(255px, 1fr));
    gap: 0.8rem;
    margin: 0.55rem 0 1rem;
}

.ax-winner-card {
    background: rgba(19, 26, 37, 0.92);
    border: 1px solid var(--ax-border);
    border-radius: 14px;
    padding: 0.85rem 0.95rem;
    display: flex;
    flex-direction: column;
    gap: 0.42rem;
}

.ax-winner-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.71rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ax-muted);
}

.ax-winner-race {
    font-size: 0.94rem;
    font-weight: 700;
    color: var(--ax-text);
    line-height: 1.25;
}

.ax-winner-driver {
    font-size: 0.9rem;
    font-weight: 700;
    color: #E2E8F0;
}

.ax-winner-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.77rem;
    color: var(--ax-muted);
    font-variant-numeric: tabular-nums;
}

.ax-team-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    padding: 0.16rem 0.55rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: var(--ax-text);
}

.ax-team-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}

.ax-race-banner {
    background: linear-gradient(125deg, #131A25 0%, #0D121B 100%);
    border: 1px solid var(--ax-border);
    border-left: 4px solid var(--ax-red);
    border-radius: 16px;
    padding: 1.1rem 1.3rem;
    margin: 0.45rem 0 0.9rem;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.9rem;
}

.ax-podium-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1rem;
}

.ax-podium-card {
    background: linear-gradient(180deg, rgba(26, 34, 48, 0.82), rgba(19, 26, 37, 0.96));
    border: 1px solid var(--ax-border);
    border-radius: 14px;
    padding: 0.9rem 1rem;
}

.ax-driver-hero {
    position: relative;
    overflow: hidden;
    border-radius: 18px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    background: linear-gradient(135deg, #131A25 0%, #0D121B 68%, #090C13 100%);
    padding: 1.3rem 1.45rem;
    margin: 0.45rem 0 1.05rem;
}

.ax-driver-hero-inner {
    display: flex;
    align-items: center;
    gap: 1.3rem;
    position: relative;
    z-index: 2;
    flex-wrap: wrap;
}

.ax-driver-ghost-num {
    position: absolute;
    right: 1.35rem;
    top: -0.3rem;
    font-size: clamp(4.5rem, 8.5vw, 7.2rem);
    font-weight: 900;
    line-height: 1;
    color: transparent;
    -webkit-text-stroke: 1.5px rgba(255, 255, 255, 0.14);
    pointer-events: none;
    user-select: none;
    z-index: 1;
    font-variant-numeric: tabular-nums;
}

.ax-driver-photo-frame {
    width: 120px;
    height: 120px;
    border-radius: 16px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.16);
    background: #0D121B;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.ax-driver-photo-frame img,
.ax-driver-photo-frame svg {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

.ax-spectrum-bar {
    display: grid;
    grid-auto-flow: column;
    grid-auto-columns: 1fr;
    height: 8px;
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.1);
    margin: 0.4rem 0 0.95rem;
}

.ax-team-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.85rem;
    margin: 0.45rem 0 1.1rem;
}

.ax-team-banner {
    border-radius: 16px;
    border: 1px solid var(--ax-border);
    padding: 0.95rem 1.1rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.85rem;
    background: linear-gradient(135deg, rgba(26, 34, 48, 0.85), rgba(13, 18, 27, 0.96));
    position: relative;
    overflow: hidden;
}

.ax-team-monogram {
    width: 42px;
    height: 42px;
    border-radius: 11px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.85rem;
    font-weight: 900;
    letter-spacing: 0.04em;
    flex-shrink: 0;
}

.ax-team-stats {
    display: grid;
    grid-template-columns: repeat(4, minmax(52px, auto));
    gap: 0.65rem;
    text-align: right;
    font-variant-numeric: tabular-nums;
}

.ax-compound-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.16rem 0.55rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}

.ax-leader-strip {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.85rem;
    margin: 0.4rem 0 0.95rem;
}

@media (max-width: 1024px) {
    [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.75rem !important;
    }

    [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        min-width: 190px !important;
        flex: 1 1 46% !important;
    }

    .ax-hero-grid,
    .ax-spotlight-grid,
    .ax-podium-grid,
    .ax-team-grid,
    .ax-leader-strip {
        grid-template-columns: 1fr;
    }

    .ax-hero {
        padding: 1.35rem 1.25rem;
    }
}

@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
        padding-top: 1.1rem !important;
    }

    [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }

    .ax-team-banner {
        flex-direction: column;
        align-items: flex-start;
    }

    .ax-team-stats {
        width: 100%;
        text-align: left;
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .ax-driver-ghost-num {
        font-size: 4rem;
        right: 0.85rem;
    }
}
</style>
"""


def _render_html(fragment: str, *, sidebar: bool = False) -> None:
    """Render an HTML fragment flush-left without blank lines so CommonMark never wraps blocks as <code>."""
    clean = "".join(line.strip() for line in fragment.splitlines() if line.strip())
    if sidebar:
        st.sidebar.markdown(clean, unsafe_allow_html=True)
    else:
        st.markdown(clean, unsafe_allow_html=True)


def inject_apexline_theme() -> None:
    """Apply the centralized dark motorsport control-room theme CSS."""
    st.markdown(_THEME_CSS, unsafe_allow_html=True)


def render_sidebar_brand() -> None:
    """Render the compact season control-room descriptor badge in the sidebar."""
    _render_html('<div class="ax-sidebar-descriptor">2025 Season / Pit Wall Analytics</div>', sidebar=True)


def render_section_header(title: str, subtitle: str | None = None) -> None:
    """Render a consistent uppercase pit-wall section heading."""
    sub_html = f'<div class="ax-section-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    _render_html(
        f'<div class="ax-section-header">'
        f'<div class="ax-section-title">{html.escape(title)}</div>'
        f"{sub_html}</div>"
    )


def render_page_banner(overline: str, title: str, subtitle: str) -> None:
    """Render a compact dark control-room subheader banner below a page's st.title."""
    _render_html(
        f'<div class="ax-race-banner"><div>'
        f'<div class="ax-overline">{html.escape(overline)}</div>'
        f'<div style="font-size:1.25rem;font-weight:800;color:#F5F7FA;line-height:1.2;">{html.escape(title)}</div>'
        f'<div style="font-size:0.88rem;color:#98A2B3;margin-top:0.2rem;">{html.escape(subtitle)}</div>'
        f"</div></div>"
    )


def render_season_hero(
    *,
    total_races: int,
    unique_winners: int,
    total_stationary: int,
    fastest_stop_str: str,
) -> None:
    """Render the Season Dashboard cinematic control-room hero section."""
    telemetry_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 120" width="100%" height="94" aria-hidden="true">'
        '<defs><linearGradient id="axLine" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#E10600" stop-opacity="0.15"/>'
        '<stop offset="55%" stop-color="#E10600" stop-opacity="0.95"/>'
        '<stop offset="100%" stop-color="#F5F7FA" stop-opacity="0.9"/>'
        "</linearGradient></defs>"
        '<line x1="0" y1="28" x2="320" y2="28" stroke="rgba(255,255,255,0.06)" stroke-dasharray="4 4"/>'
        '<line x1="0" y1="60" x2="320" y2="60" stroke="rgba(255,255,255,0.06)" stroke-dasharray="4 4"/>'
        '<line x1="0" y1="92" x2="320" y2="92" stroke="rgba(255,255,255,0.06)" stroke-dasharray="4 4"/>'
        '<polyline fill="none" stroke="url(#axLine)" stroke-width="2.5" '
        'points="8,96 48,84 86,88 126,56 164,62 206,30 246,38 286,16 312,20"/>'
        '<circle cx="206" cy="30" r="3.5" fill="#E10600"/>'
        '<circle cx="286" cy="16" r="4" fill="#F5F7FA"/>'
        "</svg>"
    )
    _render_html(
        f'<div class="ax-hero"><div class="ax-hero-grid"><div>'
        f'<div class="ax-overline">APEXLINE / 2025 SEASON</div>'
        f'<div class="ax-hero-headline">THE 2025 GRID. DECODED.</div>'
        f'<p class="ax-hero-sub">Every Grand Prix. Every pit stop. Every strategic decision.</p>'
        f'<div class="ax-chip-row">'
        f'<span class="ax-chip"><span class="ax-chip-dot" style="background:#22C55E;"></span>{int(total_races)} Grands Prix</span>'
        f'<span class="ax-chip"><span class="ax-chip-dot" style="background:#E10600;"></span>{int(unique_winners)} Race Winners</span>'
        f'<span class="ax-chip"><span class="ax-chip-dot" style="background:#38BDF8;"></span>{int(total_stationary)} Stationary Stops</span>'
        f'<span class="ax-chip"><span class="ax-chip-dot" style="background:#F59E0B;"></span>Fastest Box {html.escape(fastest_stop_str)}</span>'
        f"</div></div>"
        f'<div class="ax-hero-visual">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.35rem;">'
        f'<span style="font-size:0.7rem;font-weight:800;letter-spacing:0.12em;color:#98A2B3;text-transform:uppercase;">Season Archive Status</span>'
        f'<span style="font-size:0.7rem;font-weight:800;letter-spacing:0.08em;color:#22C55E;text-transform:uppercase;">2025 Complete</span>'
        f"</div>{telemetry_svg}"
        f'<div style="display:flex;justify-content:space-between;font-size:0.75rem;color:#98A2B3;margin-top:0.25rem;font-variant-numeric:tabular-nums;">'
        f'<span>Historical GP Scope</span><span style="color:#F5F7FA;font-weight:700;">10 Constructors · Verified</span>'
        f"</div></div></div></div>"
    )


def render_spotlight_grid(cards: list[dict[str, str]]) -> None:
    """Render a responsive 3-card spotlight row using safely escaped data fields."""
    blocks: list[str] = []
    for card in cards:
        accent = normalize_hex_color(card.get("accent"), fallback=APEXLINE_RED)
        avatar_html = ""
        if card.get("avatar_html"):
            avatar_html = (
                f'<div style="width:52px;height:52px;border-radius:12px;overflow:hidden;'
                f'border:1px solid rgba(255,255,255,0.14);flex-shrink:0;background:#0D121B;">'
                f'{card["avatar_html"]}</div>'
            )
        blocks.append(
            f'<div class="ax-card" style="border-top:3px solid {accent};">'
            f'<div class="ax-card-tag">{html.escape(card.get("tag", ""))}</div>'
            f'<div style="display:flex;align-items:center;gap:0.8rem;">{avatar_html}'
            f'<div style="min-width:0;">'
            f'<div class="ax-card-main">{html.escape(card.get("title", ""))}</div>'
            f'<div class="ax-card-value">{html.escape(card.get("value", ""))}</div>'
            f"</div></div>"
            f'<div class="ax-card-meta" style="margin-top:0.5rem;">{html.escape(card.get("meta", ""))}</div>'
            f"</div>"
        )
    _render_html(f'<div class="ax-spotlight-grid">{"".join(blocks)}</div>')


def render_winners_card_grid(winners_df: pd.DataFrame) -> None:
    """Render calendar-ordered Grand Prix winners as compact team-accented cards."""
    if winners_df.empty:
        return
    cards: list[str] = []
    for idx, row in enumerate(winners_df.itertuples(), start=1):
        round_no = int(getattr(row, "round_number", idx) or idx)
        race_name = html.escape(str(getattr(row, "meeting_name", "Grand Prix")))
        country = html.escape(str(getattr(row, "country_name", "") or ""))
        driver_name = html.escape(str(getattr(row, "driver_name", "Unknown")))
        driver_no = int(getattr(row, "driver_number", 0) or 0)
        team_name = html.escape(str(getattr(row, "team_name", "Unknown")))
        color = normalize_hex_color(getattr(row, "team_colour", None), fallback=APEXLINE_RED)
        points = getattr(row, "points", 25.0)
        pts_text = f"{float(points):.0f} pts" if pd.notna(points) else "—"
        laps = getattr(row, "number_of_laps", None)
        laps_text = f"{int(laps)} laps" if pd.notna(laps) else "—"
        cards.append(
            f'<div class="ax-winner-card" style="border-left:3px solid {color};">'
            f'<div class="ax-winner-top"><span>R{round_no:02d} · {country}</span><span>#{driver_no}</span></div>'
            f'<div class="ax-winner-race">{race_name}</div>'
            f'<div class="ax-winner-driver">{driver_name}</div>'
            f'<div class="ax-winner-foot">'
            f'<span class="ax-team-pill"><span class="ax-team-dot" style="background:{color};"></span>{team_name}</span>'
            f"<span>{laps_text} · {pts_text}</span></div></div>"
        )
    _render_html(f'<div class="ax-winners-grid">{"".join(cards)}</div>')


def render_race_podium_cards(classification_df: pd.DataFrame) -> None:
    """Highlight top-3 classified finishers cleanly with team-colour accents."""
    if classification_df.empty or "position" not in classification_df.columns:
        return
    podium = classification_df.loc[
        classification_df["position"].isin([1, 2, 3]) & ~classification_df["dsq"].fillna(False).astype(bool)
    ].sort_values("position")
    if podium.empty:
        return

    medal_accents = {1: "#F5C518", 2: "#CBD5E1", 3: "#D97706"}
    cards: list[str] = []
    for row in podium.itertuples():
        pos = int(row.position)
        team_col = normalize_hex_color(getattr(row, "team_colour", None), fallback=APEXLINE_RED)
        driver = html.escape(str(getattr(row, "driver_name", "")))
        team = html.escape(str(getattr(row, "team_name", "")))
        driver_num = int(getattr(row, "driver_number", 0) or 0)
        pts = getattr(row, "points", 0.0)
        pts_str = f"{float(pts):.0f} pts" if pd.notna(pts) else "—"
        gap = html.escape(str(getattr(row, "gap_to_leader_raw", "—") or "—"))
        gap_label = "Winner" if pos == 1 and gap in ("0", "0.0", "—") else gap
        medal = medal_accents.get(pos, "#98A2B3")
        cards.append(
            f'<div class="ax-podium-card" style="border-top:3px solid {team_col};">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.35rem;">'
            f'<span style="font-size:0.8rem;font-weight:900;color:{medal};letter-spacing:0.1em;">P{pos} PODIUM</span>'
            f'<span style="font-size:0.75rem;font-weight:700;color:#98A2B3;">#{driver_num} · {pts_str}</span></div>'
            f'<div style="font-size:1.12rem;font-weight:800;color:#F5F7FA;">{driver}</div>'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-top:0.45rem;font-size:0.8rem;color:#98A2B3;">'
            f'<span class="ax-team-pill"><span class="ax-team-dot" style="background:{team_col};"></span>{team}</span>'
            f"<span>{gap_label}</span></div></div>"
        )
    _render_html(f'<div class="ax-podium-grid">{"".join(cards)}</div>')


def bytes_or_svg_to_img_tag(
    *,
    image_bytes: bytes | None,
    svg_markup: str,
    alt_text: str,
) -> str:
    """Encode verified image bytes or fallback SVG safely into an <img> tag."""
    safe_alt = html.escape(alt_text)
    if image_bytes:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        return f'<img src="data:image/png;base64,{b64}" alt="{safe_alt}" />'
    return svg_markup


def render_driver_hero_banner(
    *,
    full_name: str,
    acronym: str,
    driver_number: int,
    teams: list[str],
    accent_color: str,
    media_html: str,
) -> None:
    """Render the Driver Profile editorial spotlight header with ghost car number."""
    safe_color = normalize_hex_color(accent_color, fallback=APEXLINE_RED)
    team_pills = "".join(
        f'<span class="ax-team-pill"><span class="ax-team-dot" style="background:{safe_color};"></span>{html.escape(t)}</span>'
        for t in (teams or ["2025 Grid"])
    )
    _render_html(
        f'<div class="ax-driver-hero" style="border-left:4px solid {safe_color};background:radial-gradient(circle at 82% 28%, {safe_color}33, transparent 52%), linear-gradient(135deg, #131A25 0%, #0D121B 75%);">'
        f'<div class="ax-driver-ghost-num">#{int(driver_number)}</div>'
        f'<div class="ax-driver-hero-inner"><div class="ax-driver-photo-frame">{media_html}</div><div>'
        f'<div class="ax-overline">2025 DRIVER TELEMETRY</div>'
        f'<div style="font-size:clamp(1.6rem,3vw,2.35rem);font-weight:900;letter-spacing:-0.02em;color:#F5F7FA;line-height:1.05;text-transform:uppercase;">'
        f"{html.escape(full_name)}</div>"
        f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:0.5rem;margin-top:0.55rem;">'
        f'<span class="ax-chip">#{int(driver_number)}</span>'
        f'<span class="ax-chip">{html.escape(acronym)}</span>'
        f"{team_pills}</div></div></div></div>"
    )


def _team_monogram(team_name: str) -> str:
    words = [w for w in str(team_name).replace("-", " ").split() if w.lower() not in {"f1", "racing", "team"}]
    if not words:
        return "F1"
    if len(words) == 1:
        return words[0][:3].upper()
    return "".join(w[0] for w in words[:3]).upper()


def render_constructor_spectrum(teams_df: pd.DataFrame) -> None:
    """Render a vertical-slice colour spectrum inspired by grid constructor banners."""
    if teams_df.empty:
        return
    segments = []
    for row in teams_df.itertuples():
        color = normalize_hex_color(getattr(row, "team_colour", None), fallback="#6B7280")
        name = html.escape(str(getattr(row, "team_name", "Team")))
        segments.append(f'<div title="{name}" style="background:{color};"></div>')
    _render_html(f'<div class="ax-spectrum-bar">{"".join(segments)}</div>')


def render_constructor_banner_grid(teams_df: pd.DataFrame) -> None:
    """Render compact glassmorphic constructor comparison cards dynamically from DB rows."""
    if teams_df.empty:
        return
    cards: list[str] = []
    for row in teams_df.itertuples():
        name = str(getattr(row, "team_name", "Unknown"))
        color = normalize_hex_color(getattr(row, "team_colour", None), fallback="#6B7280")
        monogram = html.escape(_team_monogram(name))
        wins = int(getattr(row, "wins", 0) or 0)
        podiums = int(getattr(row, "podiums", 0) or 0)
        points = float(getattr(row, "total_gp_points", 0.0) or 0.0)
        dnfs = int(getattr(row, "dnf_count", 0) or 0)
        avg_stop = getattr(row, "avg_stop_duration_seconds", None)
        stop_str = f"{float(avg_stop):.3f}s" if pd.notna(avg_stop) else "N/A"
        cards.append(
            f'<div class="ax-team-banner" style="border-left:4px solid {color};background:linear-gradient(115deg, {color}24 0%, rgba(19,26,37,0.95) 45%, rgba(13,18,27,0.98) 100%);">'
            f'<div style="display:flex;align-items:center;gap:0.8rem;min-width:0;">'
            f'<div class="ax-team-monogram" style="background:{color}26;border:1px solid {color}88;color:#F5F7FA;">{monogram}</div>'
            f'<div style="min-width:0;">'
            f'<div style="font-size:1.06rem;font-weight:800;color:#F5F7FA;line-height:1.2;">{html.escape(name)}</div>'
            f'<div style="font-size:0.76rem;color:#98A2B3;margin-top:0.2rem;">Avg Box Stop: <strong style="color:#F5F7FA;">{stop_str}</strong></div>'
            f"</div></div>"
            f'<div class="ax-team-stats">'
            f'<div><div style="font-size:0.65rem;color:#98A2B3;text-transform:uppercase;letter-spacing:0.08em;">Pts</div><div style="font-size:1.05rem;font-weight:800;color:#F5F7FA;">{points:.0f}</div></div>'
            f'<div><div style="font-size:0.65rem;color:#98A2B3;text-transform:uppercase;letter-spacing:0.08em;">Wins</div><div style="font-size:1.05rem;font-weight:800;color:#F5F7FA;">{wins}</div></div>'
            f'<div><div style="font-size:0.65rem;color:#98A2B3;text-transform:uppercase;letter-spacing:0.08em;">Podiums</div><div style="font-size:1.05rem;font-weight:800;color:#F5F7FA;">{podiums}</div></div>'
            f'<div><div style="font-size:0.65rem;color:#98A2B3;text-transform:uppercase;letter-spacing:0.08em;">DNFs</div><div style="font-size:1.05rem;font-weight:800;color:#F59E0B;">{dnfs}</div></div>'
            f"</div></div>"
        )
    _render_html(f'<div class="ax-team-grid">{"".join(cards)}</div>')


def render_pit_wall_top3_strip(rows_df: pd.DataFrame, *, mode: str) -> None:
    """Render compact Top-3 podium leaderboard cards for Fastest Stops or Longest Stints."""
    if rows_df.empty:
        return
    top = rows_df.head(3)
    cards: list[str] = []
    for idx, row in enumerate(top.itertuples(), start=1):
        color = normalize_hex_color(getattr(row, "team_colour", None), fallback=APEXLINE_RED)
        driver = html.escape(str(getattr(row, "driver_name", "")))
        team = html.escape(str(getattr(row, "team_name", "")))
        race = html.escape(str(getattr(row, "meeting_name", "")))
        if mode == "stops":
            primary = f"{float(row.stop_duration_seconds):.3f} s"
            meta = f"{race} · Lap {int(row.lap_number)} · Lane {float(row.lane_duration_seconds):.3f} s"
            badge_html = ""
        else:
            compound = str(getattr(row, "compound", "UNKNOWN") or "UNKNOWN").upper()
            bg, fg, _ = _COMPOUND_BADGE_MAP.get(compound, _COMPOUND_BADGE_MAP["UNKNOWN"])
            primary = f"{int(row.stint_laps)} Laps"
            meta = f"{race} · Laps {int(row.lap_start)}–{int(row.lap_end)}"
            badge_html = (
                f'<span class="ax-compound-badge" style="background:{bg};color:{fg};">'
                f"{html.escape(compound)}</span>"
            )
        cards.append(
            f'<div class="ax-card" style="padding:0.9rem 1rem;border-top:2px solid {color};">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:0.4rem;">'
            f'<span class="ax-card-tag" style="margin:0;">RANK #{idx}</span>{badge_html}</div>'
            f'<div class="ax-card-value" style="font-size:1.45rem;margin-top:0.35rem;">{primary}</div>'
            f'<div style="font-size:0.95rem;font-weight:700;color:#F5F7FA;">{driver}</div>'
            f'<div class="ax-card-meta" style="margin-top:0.25rem;">{team} · {meta}</div></div>'
        )
    _render_html(f'<div class="ax-leader-strip">{"".join(cards)}</div>')


def render_race_banner(
    *,
    round_number: int,
    meeting_name: str,
    country_name: str,
    circuit_short_name: str,
    circuit_type: Any,
) -> None:
    """Render a race-control header banner with round and circuit metadata."""
    c_type = html.escape(str(circuit_type or "Unknown"))
    _render_html(
        f'<div class="ax-race-banner"><div>'
        f'<div class="ax-overline">ROUND {int(round_number):02d} · RACE CONTROL</div>'
        f'<div style="font-size:clamp(1.35rem,2.4vw,1.85rem);font-weight:900;color:#F5F7FA;line-height:1.15;">'
        f"{html.escape(meeting_name)}</div></div>"
        f'<div class="ax-chip-row">'
        f'<span class="ax-chip">{html.escape(country_name)}</span>'
        f'<span class="ax-chip">{html.escape(circuit_short_name)}</span>'
        f'<span class="ax-chip">{c_type}</span></div></div>'
    )


def render_weather_telemetry_banner(
    *,
    had_rain: bool,
    track_band: Any,
    observation_count: int,
) -> None:
    """Render a compact telemetry status strip summarizing session rainfall and sample count."""
    if had_rain:
        status_label = "Wet · Rain Observed"
        dot_color = APEXLINE_AMBER
        border_tint = "rgba(245, 158, 11, 0.45)"
    else:
        status_label = "Dry · No Rain Observed"
        dot_color = APEXLINE_GREEN
        border_tint = "rgba(34, 197, 94, 0.40)"

    band_str = html.escape(str(track_band or "N/A"))
    _render_html(
        f'<div class="ax-card" style="padding:0.85rem 1.15rem;margin-bottom:0.85rem;border-left:4px solid {dot_color};border-color:{border_tint};display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.75rem;">'
        f'<div style="display:flex;align-items:center;gap:0.55rem;">'
        f'<span class="ax-team-dot" style="background:{dot_color};width:10px;height:10px;"></span>'
        f'<span style="font-size:1rem;font-weight:800;color:#F5F7FA;text-transform:uppercase;letter-spacing:0.04em;">{status_label}</span></div>'
        f'<div class="ax-chip-row"><span class="ax-chip">Track Band: {band_str}</span>'
        f'<span class="ax-chip">{int(observation_count)} Telemetry Samples</span></div></div>'
    )
