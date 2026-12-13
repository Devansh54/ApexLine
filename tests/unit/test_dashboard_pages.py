"""Offline unit tests for ApexLine P4 Streamlit components, architecture boundaries, and mocked pages."""

from __future__ import annotations

from email.message import Message
from io import BytesIO
import ast
import math
from pathlib import Path
import runpy
import socket
import sys
from typing import Any
import urllib.error
import urllib.request

import pandas as pd
from PIL import Image
import plotly.graph_objects as go
import pytest
from streamlit.testing.v1 import AppTest

from app.components.charts import (
    build_driver_position_chart,
    build_tyre_strategy_chart,
    prepare_valid_stints_for_chart,
    style_apexline_chart,
)
from app.components.theme import bytes_or_svg_to_img_tag
from app.components.ui_helpers import (
    COMPOUND_COLORS,
    build_driver_avatar_svg,
    build_team_color_map,
    classify_result_status,
    format_classification_table,
    format_decimal,
    format_fastest_stops_table,
    format_longest_stints_table,
    format_pit_stops_by_race_table,
    format_pit_stops_table,
    format_strategy_comparison_table,
    format_temp_band_pit_table,
    format_weather_condition_pit_table,
    get_cached_driver_headshot_bytes,
    load_driver_headshot_bytes,
    normalize_hex_color,
)
import app.data_access.analytics as analytics_data_access
import app.pages.driver_profile as driver_profile_page
import app.pages.pit_wall as pit_wall_page
import app.pages.race_explorer as race_explorer_page
import app.pages.season_dashboard as season_dashboard_page
import app.pages.team_comparison as team_comparison_page


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def _sample_data_map() -> dict[str, pd.DataFrame]:
    return {
        "get_season_summary": pd.DataFrame(
            [
                {
                    "total_races": 24,
                    "unique_winners": 4,
                    "total_stationary_stops": 650,
                    "total_pit_records": 821,
                    "fastest_stop_seconds": 1.80,
                    "fastest_stop_lane_seconds": 27.853,
                    "fastest_stop_holder": "Oscar PIASTRI - McLaren (Qatar Grand Prix)",
                }
            ]
        ),
        "get_season_winners": pd.DataFrame(
            [
                {
                    "round_number": 1,
                    "session_key": 9693,
                    "meeting_key": 1254,
                    "year": 2025,
                    "meeting_name": "Australian Grand Prix",
                    "country_name": "Australia",
                    "race_start": "2025-03-16",
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "name_acronym": "NOR",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "number_of_laps": 57,
                    "duration_seconds": 6126.3,
                    "points": 25.0,
                }
            ]
        ),
        "get_race_selector": pd.DataFrame(
            [
                {
                    "round_number": 1,
                    "session_key": 9693,
                    "meeting_key": 1254,
                    "year": 2025,
                    "meeting_name": "Australian Grand Prix",
                    "country_name": "Australia",
                    "circuit_short_name": "Melbourne",
                    "circuit_type": "Temporary - Road",
                    "race_start": "2025-03-16",
                }
            ]
        ),
        "get_race_classification": pd.DataFrame(
            [
                {
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "position": 1,
                    "number_of_laps": 57,
                    "gap_to_leader_raw": "0",
                    "points": 25.0,
                    "dnf": False,
                    "dns": False,
                    "dsq": False,
                },
                {
                    "driver_number": 30,
                    "driver_name": "Liam LAWSON",
                    "team_name": "Red Bull Racing",
                    "team_colour": "3671C6",
                    "position": None,
                    "number_of_laps": 46,
                    "gap_to_leader_raw": None,
                    "points": 0.0,
                    "dnf": True,
                    "dns": False,
                    "dsq": False,
                },
            ]
        ),
        "get_race_pit_stops": pd.DataFrame(
            [
                {
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "lap_number": 2,
                    "stop_duration_seconds": None,
                    "lane_duration_seconds": 13.3,
                },
                {
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "lap_number": 44,
                    "stop_duration_seconds": 2.41,
                    "lane_duration_seconds": 21.54,
                },
            ]
        ),
        "get_race_weather": pd.DataFrame(
            [
                {
                    "avg_air_temp": 15.8,
                    "avg_track_temp": 18.8,
                    "max_track_temp": 21.2,
                    "avg_humidity": 91.0,
                    "had_rain": True,
                    "observation_count": 178,
                    "track_temperature_band": "Below 30°C",
                }
            ]
        ),
        "get_race_tyre_stints": pd.DataFrame(
            [
                {
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "stint_number": 1,
                    "compound": "INTERMEDIATE",
                    "lap_start": 1,
                    "lap_end": 44,
                    "stint_laps": 44,
                    "tyre_age_at_start": 0,
                    "is_valid_lap_range": True,
                },
                {
                    "driver_number": 30,
                    "driver_name": "Liam LAWSON",
                    "team_name": "Red Bull Racing",
                    "stint_number": 3,
                    "compound": "INTERMEDIATE",
                    "lap_start": 3,
                    "lap_end": 1,
                    "stint_laps": None,
                    "tyre_age_at_start": 0,
                    "is_valid_lap_range": False,
                },
            ]
        ),
        "get_driver_selector": pd.DataFrame(
            [
                {
                    "driver_number": 30,
                    "full_name": "Liam LAWSON",
                    "name_acronym": "LAW",
                    "headshot_url": None,
                }
            ]
        ),
        "get_driver_kpis": pd.DataFrame(
            [
                {
                    "wins": 0,
                    "podiums": 0,
                    "dnfs": 1,
                    "dns_count": 0,
                    "dsq_count": 0,
                    "average_classified_position": float("nan"),
                    "classified_races": 0,
                    "races_entered": 2,
                    "teams_raced_for": 2,
                }
            ]
        ),
        "get_driver_race_history": pd.DataFrame(
            [
                {
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "team_name": "Red Bull Racing",
                    "team_colour": "3671C6",
                    "position": None,
                    "number_of_laps": 46,
                    "gap_to_leader_raw": None,
                    "points": 0.0,
                    "dnf": True,
                    "dns": False,
                    "dsq": False,
                },
                {
                    "round_number": 3,
                    "meeting_name": "Japanese Grand Prix",
                    "team_name": "Racing Bulls",
                    "team_colour": "6692FF",
                    "position": 17,
                    "number_of_laps": 52,
                    "gap_to_leader_raw": "+1 LAP",
                    "points": 0.0,
                    "dnf": False,
                    "dns": False,
                    "dsq": False,
                },
            ]
        ),
        "get_team_comparison": pd.DataFrame(
            [
                {
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "wins": 14,
                    "podiums": 34,
                    "top_10_finishes": 45,
                    "total_gp_points": 800.0,
                    "dnf_count": 2,
                    "dns_count": 0,
                    "dsq_count": 2,
                    "measured_stop_count": 60,
                    "avg_stop_duration_seconds": 2.35,
                    "avg_lane_duration_seconds": 21.5,
                },
                {
                    "team_name": "Alpine",
                    "team_colour": "0093CC",
                    "wins": 0,
                    "podiums": 0,
                    "top_10_finishes": 5,
                    "total_gp_points": 20.0,
                    "dnf_count": 4,
                    "dns_count": 0,
                    "dsq_count": 1,
                    "measured_stop_count": 50,
                    "avg_stop_duration_seconds": None,
                    "avg_lane_duration_seconds": 23.1,
                },
            ]
        ),
        "get_fastest_stationary_stops": pd.DataFrame(
            [
                {
                    "pit_stop_id": 1,
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "lap_number": 44,
                    "stop_duration_seconds": 2.41,
                    "lane_duration_seconds": 21.54,
                }
            ]
        ),
        "get_longest_valid_stints": pd.DataFrame(
            [
                {
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "driver_number": 4,
                    "driver_name": "Lando NORRIS",
                    "team_name": "McLaren",
                    "team_colour": "FF8000",
                    "compound": "INTERMEDIATE",
                    "stint_number": 1,
                    "lap_start": 1,
                    "lap_end": 44,
                    "stint_laps": 44,
                    "tyre_age_at_start": 0,
                }
            ]
        ),
        "get_pit_stops_per_race": pd.DataFrame(
            [
                {
                    "session_key": 9693,
                    "round_number": 1,
                    "meeting_name": "Australian Grand Prix",
                    "country_name": "Australia",
                    "year": 2025,
                    "total_pit_records": 82,
                    "measured_stationary_stops": 34,
                }
            ]
        ),
    }


def _numbered_query_map() -> dict[int, pd.DataFrame]:
    return {
        21: pd.DataFrame(
            [{"strategy_group": "1-stop", "total_entries": 232, "classified_count": 214, "dnf_count": 18, "avg_classified_position": 9.16}]
        ),
        25: pd.DataFrame(
            [{"race_condition": "Wet", "race_sample_size": 6, "total_pit_records": 266, "avg_pit_records_per_race": 44.33, "total_stationary_stops": 160, "avg_stationary_stops_per_race": 26.67}]
        ),
        26: pd.DataFrame(
            [{"track_temperature_band": "Below 30°C", "band_order": 1, "race_count": 8, "total_pit_records": 289, "avg_pit_records_per_race": 36.13, "total_stationary_stops": 200, "avg_stationary_stops_per_race": 25.0}]
        ),
    }


@pytest.fixture
def mock_analytics(monkeypatch: pytest.MonkeyPatch) -> None:
    sample_data = _sample_data_map()
    numbered_data = _numbered_query_map()

    def fake_run_analytics(contract, *args, **kwargs):
        return sample_data[contract.__name__].copy()

    def fake_run_numbered(query_number: int, **params):
        return numbered_data[query_number].copy()

    for mod in (
        analytics_data_access,
        season_dashboard_page,
        race_explorer_page,
        driver_profile_page,
        team_comparison_page,
        pit_wall_page,
    ):
        if hasattr(mod, "run_analytics"):
            monkeypatch.setattr(mod, "run_analytics", fake_run_analytics)
        if hasattr(mod, "run_numbered_query"):
            monkeypatch.setattr(mod, "run_numbered_query", fake_run_numbered)


def test_ui_helpers_formatting_and_colors() -> None:
    assert normalize_hex_color("ff8000") == "#FF8000"
    assert normalize_hex_color("#3671c6") == "#3671C6"
    assert normalize_hex_color("bad") == "#6B7280"
    assert normalize_hex_color(None) == "#6B7280"

    assert format_decimal(None) == "N/A"
    assert format_decimal(float("nan")) == "N/A"
    assert format_decimal(2.3456, 3, " s") == "2.346 s"

    assert classify_result_status(pd.Series({"position": 1, "dnf": False, "dns": False, "dsq": False})) == "P1"
    assert classify_result_status(pd.Series({"position": None, "dnf": True, "dns": False, "dsq": False})) == "DNF"
    assert classify_result_status(pd.Series({"position": None, "dnf": False, "dns": True, "dsq": False})) == "DNS"
    assert classify_result_status(pd.Series({"position": None, "dnf": False, "dns": False, "dsq": True})) == "DSQ"

    cls_table = format_classification_table(_sample_data_map()["get_race_classification"])
    assert list(cls_table["Pos"]) == ["P1", "DNF"]

    pit_table = format_pit_stops_table(_sample_data_map()["get_race_pit_stops"])
    assert list(pit_table["Stationary Stop (s)"]) == ["—", "2.410"]

    colors = build_team_color_map(_sample_data_map()["get_team_comparison"])
    assert colors["McLaren"] == "#FF8000"


def test_tyre_strategy_chart_builds_horizontal_bars_and_excludes_invalid_ranges() -> None:
    sample = _sample_data_map()
    valid_df, excluded = prepare_valid_stints_for_chart(sample["get_race_tyre_stints"])
    assert len(valid_df) == 1
    assert excluded == 1

    fig, excluded_fig = build_tyre_strategy_chart(
        sample["get_race_tyre_stints"],
        sample["get_race_classification"],
    )
    assert excluded_fig == 1
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    trace = fig.data[0]
    assert trace.orientation == "h"
    assert trace.name == "INTERMEDIATE"
    assert trace.marker.color == COMPOUND_COLORS["INTERMEDIATE"]
    # DEF-002: dark text on bright green INTERMEDIATE bar for WCAG contrast
    assert trace.textfont.color == "#111827"

    # Verify contrast across SOFT (dark red -> white), MEDIUM/HARD/INTERMEDIATE (bright -> dark)
    multi_stints = pd.DataFrame(
        [
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 1, "compound": "SOFT", "lap_start": 1, "lap_end": 15, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 2, "compound": "MEDIUM", "lap_start": 16, "lap_end": 35, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 3, "compound": "HARD", "lap_start": 36, "lap_end": 50, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 4, "driver_name": "Lando NORRIS", "team_name": "McLaren", "stint_number": 4, "compound": "INTERMEDIATE", "lap_start": 51, "lap_end": 57, "tyre_age_at_start": 0, "is_valid_lap_range": True},
        ]
    )
    multi_fig, _ = build_tyre_strategy_chart(multi_stints)
    text_colors_by_compound = {t.name: t.textfont.color for t in multi_fig.data}
    assert text_colors_by_compound == {
        "SOFT": "#FFFFFF",
        "MEDIUM": "#111827",
        "HARD": "#111827",
        "INTERMEDIATE": "#111827",
    }


def test_driver_position_chart_handles_empty_or_unclassified() -> None:
    assert build_driver_position_chart(pd.DataFrame()) is None
    only_dnf = pd.DataFrame([{"round_number": 1, "position": math.nan, "team_name": "Red Bull Racing"}])
    assert build_driver_position_chart(only_dnf) is None


def test_app_has_no_openf1_or_ingestion_imports() -> None:
    app_dir = PROJECT_ROOT / "app"
    for py_file in app_dir.rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(("requests", "src.ingestion")), (
                        f"Forbidden import {alias.name} in {py_file}"
                    )
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(("requests", "src.ingestion")), (
                    f"Forbidden import-from {node.module} in {py_file}"
                )


def _run_page(page_name: str) -> AppTest:
    return AppTest.from_file(str(PROJECT_ROOT / "app" / "pages" / page_name)).run(timeout=30)


def test_all_five_pages_render_cleanly_with_mocked_data(mock_analytics: None) -> None:
    for page_name, expected_title in (
        ("season_dashboard.py", "2025 Formula 1 Season Dashboard"),
        ("race_explorer.py", "Race Explorer"),
        ("driver_profile.py", "Driver Profile"),
        ("team_comparison.py", "Team Comparison"),
        ("pit_wall.py", "Pit Wall Leaderboards"),
    ):
        app = _run_page(page_name)
        assert not app.exception, f"Exceptions on {page_name}: {app.exception}"
        assert not app.error, f"Errors on {page_name}: {app.error}"
        assert any(expected_title in t.value for t in app.title)


def test_pages_handle_database_error_without_traceback_or_secrets(monkeypatch: pytest.MonkeyPatch) -> None:
    def failing_analytics(*args, **kwargs):
        raise RuntimeError("simulated DB failure with internal_secret_token_xyz")

    monkeypatch.setattr(analytics_data_access, "run_analytics", failing_analytics)
    monkeypatch.setattr(season_dashboard_page, "run_analytics", failing_analytics)
    app = _run_page("season_dashboard.py")
    assert not app.exception
    assert len(app.error) == 1
    assert "internal_secret_token_xyz" not in app.error[0].value
    assert "apexline-postgres" in app.error[0].value


def _valid_png_bytes(width: int = 4, height: int = 4) -> bytes:
    buf = BytesIO()
    Image.new("RGB", (width, height), color=(225, 6, 0)).save(buf, format="PNG")
    return buf.getvalue()


class _FakeHTTPSHandler(urllib.request.HTTPSHandler):
    """Test handler mimicking urllib HTTPS responses and 302 redirects without real sockets."""

    def __init__(self, routes: dict[str, Any]) -> None:
        super().__init__()
        self.routes = routes
        self.calls: list[str] = []

    def https_open(self, req: urllib.request.Request):  # noqa: ANN201
        self.calls.append(req.full_url)
        outcome = self.routes[req.full_url]
        if isinstance(outcome, Exception):
            raise outcome
        status, headers_dict, body = outcome
        msg = Message()
        for k, v in headers_dict.items():
            msg[k] = v
        resp = urllib.response.addinfourl(BytesIO(body), msg, req.full_url, code=status)
        resp.msg = "Redirect" if 300 <= status < 400 else "OK"
        return resp


def _mock_public_dns(monkeypatch: pytest.MonkeyPatch, ip: str = "93.184.216.34") -> None:
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda host, port, *args, **kwargs: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, port))],
    )


def test_def006_image_loader_security_allowlist_redirects_limits_and_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    png_bytes = _valid_png_bytes()
    _mock_public_dns(monkeypatch)

    # 1. Valid allowed-host image succeeds
    handler = _FakeHTTPSHandler(
        {"https://media.formula1.com/ok.png": (200, {"Content-Type": "image/png", "Content-Length": str(len(png_bytes))}, png_bytes)}
    )
    assert load_driver_headshot_bytes("https://media.formula1.com/ok.png", extra_handlers=(handler,)) == png_bytes

    # 2. Missing URL variants return None without network IO
    assert load_driver_headshot_bytes(None) is None
    assert load_driver_headshot_bytes("   ") is None
    assert load_driver_headshot_bytes(float("nan")) is None

    # 3. Invalid schemes, embedded credentials, and non-443 ports rejected before network
    for bad_url in (
        "http://media.formula1.com/ok.png",
        "file:///etc/passwd",
        "ftp://media.formula1.com/ok.png",
        "https://user:secret@media.formula1.com/ok.png",
        "https://media.formula1.com:8443/ok.png",
    ):
        assert load_driver_headshot_bytes(bad_url) is None

    # 4. Unapproved hostnames & raw IPs rejected before network
    assert load_driver_headshot_bytes("https://evil.example/ok.png") is None
    assert load_driver_headshot_bytes("https://151.101.1.1/ok.png") is None

    # 5. Private / loopback / link-local / IPv4-mapped loopback DNS results blocked
    for unsafe_ip in ("127.0.0.1", "10.0.0.5", "169.254.169.254", "::1", "::ffff:127.0.0.1"):
        _mock_public_dns(monkeypatch, ip=unsafe_ip)
        assert load_driver_headshot_bytes("https://media.formula1.com/ok.png", extra_handlers=(handler,)) is None

    # DNS failure fails closed
    monkeypatch.setattr(socket, "getaddrinfo", lambda *args, **kwargs: (_ for _ in ()).throw(socket.gaierror("fail")))
    assert load_driver_headshot_bytes("https://media.formula1.com/ok.png", extra_handlers=(handler,)) is None

    _mock_public_dns(monkeypatch)

    # 6. Redirect to unapproved hostname or localhost must be blocked without contacting target
    redirect_evil = _FakeHTTPSHandler(
        {
            "https://media.formula1.com/redir_evil.png": (302, {"Location": "https://evil.example/pwn.png"}, b""),
            "https://evil.example/pwn.png": (200, {"Content-Type": "image/png"}, png_bytes),
        }
    )
    assert load_driver_headshot_bytes("https://media.formula1.com/redir_evil.png", extra_handlers=(redirect_evil,)) is None
    assert "https://evil.example/pwn.png" not in redirect_evil.calls

    # 7. Allowed relative/same-host HTTPS redirect succeeds cleanly
    redirect_ok = _FakeHTTPSHandler(
        {
            "https://media.formula1.com/old.png": (302, {"Location": "/v2/new.png"}, b""),
            "https://media.formula1.com/v2/new.png": (200, {"Content-Type": "image/png"}, png_bytes),
        }
    )
    assert load_driver_headshot_bytes("https://media.formula1.com/old.png", extra_handlers=(redirect_ok,)) == png_bytes

    # 8. HTTP failure returns None cleanly
    http_fail = _FakeHTTPSHandler(
        {"https://media.formula1.com/404.png": urllib.error.HTTPError("https://media.formula1.com/404.png", 404, "Not Found", {}, None)}
    )
    assert load_driver_headshot_bytes("https://media.formula1.com/404.png", extra_handlers=(http_fail,)) is None

    # 9. Request timeout returns None cleanly
    timeout_handler = _FakeHTTPSHandler({"https://media.formula1.com/slow.png": TimeoutError("timed out")})
    assert load_driver_headshot_bytes("https://media.formula1.com/slow.png", extra_handlers=(timeout_handler,)) is None

    # 10. Missing Content-Type still succeeds when bytes verify as real image
    no_ctype = _FakeHTTPSHandler({"https://media.formula1.com/noctype.png": (200, {}, png_bytes)})
    assert load_driver_headshot_bytes("https://media.formula1.com/noctype.png", extra_handlers=(no_ctype,)) == png_bytes

    # 11. Invalid non-image bytes / HTML Content-Type rejected cleanly
    html_resp = _FakeHTTPSHandler({"https://media.formula1.com/html": (200, {"Content-Type": "text/html"}, b"<html>bad</html>")})
    assert load_driver_headshot_bytes("https://media.formula1.com/html", extra_handlers=(html_resp,)) is None
    garbage_resp = _FakeHTTPSHandler({"https://media.formula1.com/garbage": (200, {}, b"not-an-image")})
    assert load_driver_headshot_bytes("https://media.formula1.com/garbage", extra_handlers=(garbage_resp,)) is None

    # 12. Corrupt truncated PNG rejected cleanly
    corrupt_png = _FakeHTTPSHandler({"https://media.formula1.com/corrupt.png": (200, {"Content-Type": "image/png"}, png_bytes[:12])})
    assert load_driver_headshot_bytes("https://media.formula1.com/corrupt.png", extra_handlers=(corrupt_png,)) is None

    # 13 & 14. Oversized declared Content-Length and spoofed small Content-Length with oversized streamed payload rejected
    declared_too_big = _FakeHTTPSHandler(
        {"https://media.formula1.com/big_header.png": (200, {"Content-Type": "image/png", "Content-Length": "999999"}, png_bytes)}
    )
    assert load_driver_headshot_bytes("https://media.formula1.com/big_header.png", max_bytes=128, extra_handlers=(declared_too_big,)) is None

    spoofed_cl_and_stream = _FakeHTTPSHandler(
        {"https://media.formula1.com/spoof.png": (200, {"Content-Type": "image/png", "Content-Length": "10"}, b"X" * 5000)}
    )
    assert load_driver_headshot_bytes("https://media.formula1.com/spoof.png", max_bytes=200, extra_handlers=(spoofed_cl_and_stream,)) is None

    # 15. Excessive image dimensions (> 2048px wide) rejected before pixel buffer allocation
    huge_dim_png = _valid_png_bytes(width=2050, height=4)
    huge_handler = _FakeHTTPSHandler({"https://media.formula1.com/huge.png": (200, {"Content-Type": "image/png"}, huge_dim_png)})
    assert load_driver_headshot_bytes("https://media.formula1.com/huge.png", extra_handlers=(huge_handler,)) is None


def test_def006_cache_reuse_and_clear_triggers_retry(monkeypatch: pytest.MonkeyPatch) -> None:
    import app.components.ui_helpers as ui_helpers
    import streamlit as st_mod

    png_bytes = _valid_png_bytes()
    calls: list[str] = []

    def fake_loader(url: Any, timeout: float = 2.5):
        calls.append(str(url))
        return None if len(calls) == 1 else png_bytes

    st_mod.cache_data.clear()
    monkeypatch.setattr(ui_helpers, "load_driver_headshot_bytes", fake_loader)

    # First miss is cached so immediate rerun does not repeat failing network request
    assert get_cached_driver_headshot_bytes("https://media.formula1.com/cached.png") is None
    assert get_cached_driver_headshot_bytes("https://media.formula1.com/cached.png") is None
    assert len(calls) == 1

    # Clearing cache retries and caches successful bytes cleanly
    st_mod.cache_data.clear()
    assert get_cached_driver_headshot_bytes("https://media.formula1.com/cached.png") == png_bytes
    assert get_cached_driver_headshot_bytes("https://media.formula1.com/cached.png") == png_bytes
    assert len(calls) == 2


def test_def006_driver_profile_renders_valid_and_offline_fallback(
    mock_analytics: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.components.ui_helpers as ui_helpers
    import streamlit as st_mod

    sample = _sample_data_map()
    sample["get_driver_selector"] = pd.DataFrame(
        [{"driver_number": 30, "full_name": "Liam LAWSON", "name_acronym": "LAW", "headshot_url": "https://media.formula1.com/lawson.png"}]
    )
    monkeypatch.setattr(analytics_data_access, "run_analytics", lambda contract, *args, **kwargs: sample[contract.__name__].copy())

    # Offline / unreachable image host falls back cleanly without breaking page
    st_mod.cache_data.clear()
    monkeypatch.setattr(ui_helpers, "get_cached_driver_headshot_bytes", lambda url: None)
    offline_app = _run_page("driver_profile.py")
    assert not offline_app.exception
    assert not offline_app.error
    assert any("headshot unavailable" in c.value.lower() for c in offline_app.caption)

    # Reachable headshot omits fallback caption
    st_mod.cache_data.clear()
    monkeypatch.setattr(ui_helpers, "get_cached_driver_headshot_bytes", lambda url: _valid_png_bytes())
    online_app = _run_page("driver_profile.py")
    assert not online_app.exception
    assert not online_app.error
    assert not any("headshot unavailable" in c.value.lower() for c in online_app.caption)

    svg = build_driver_avatar_svg("Franco COLAPINTO", None, 43)
    assert "<svg" in svg and "#43" in svg and "FC" in svg
    escaped_svg = build_driver_avatar_svg("Test", "<X>", 99)
    assert "&lt;X&gt;" in escaped_svg and "<X>" not in escaped_svg


def test_def008_pit_wall_table_formatters_replace_raw_columns_and_preserve_values() -> None:
    sample = _sample_data_map()
    numbered = _numbered_query_map()

    fast = sample["get_fastest_stationary_stops"].copy()
    fast.insert(0, "Rank", [1])
    fast_disp = format_fastest_stops_table(fast)
    assert list(fast_disp.columns) == ["Rank", "Grand Prix", "Driver", "Team", "Lap", "Stationary Stop (s)", "Pit Lane (s)"]
    assert fast_disp.iloc[0]["Stationary Stop (s)"] == 2.41

    stint = sample["get_longest_valid_stints"].copy()
    stint.insert(0, "Rank", [1])
    stint_disp = format_longest_stints_table(stint)
    assert list(stint_disp.columns) == [
        "Rank", "Grand Prix", "Driver", "Team", "Compound", "Stint #", "Start Lap", "End Lap", "Valid Laps", "Start Tyre Age (Laps)"
    ]
    assert stint_disp.iloc[0]["Valid Laps"] == 44

    by_race_disp = format_pit_stops_by_race_table(sample["get_pit_stops_per_race"])
    assert list(by_race_disp.columns) == ["Round", "Grand Prix", "Country", "Pit-Lane Records", "Stationary Stops"]
    assert by_race_disp.iloc[0]["Pit-Lane Records"] == 82

    q21_disp = format_strategy_comparison_table(numbered[21])
    assert list(q21_disp.columns) == ["Strategy Group", "Entries", "Classified Finishes", "DNFs", "Avg Classified Pos"]
    assert q21_disp.iloc[0]["Entries"] == 232

    q25_disp = format_weather_condition_pit_table(numbered[25])
    assert list(q25_disp.columns) == ["Condition", "Races (n)", "Pit-Lane Records", "Avg Records / Race", "Stationary Stops", "Avg Stationary / Race"]
    assert q25_disp.iloc[0]["Races (n)"] == 6

    q26_disp = format_temp_band_pit_table(numbered[26])
    assert "band_order" not in q26_disp.columns
    assert list(q26_disp.columns) == ["Track Temp Band", "Races (n)", "Pit-Lane Records", "Avg Records / Race", "Stationary Stops", "Avg Stationary / Race"]

    # Empty input returns expected clean display headers
    assert list(format_temp_band_pit_table(pd.DataFrame()).columns) == list(q26_disp.columns)


def test_def009_tyre_chart_short_stint_threshold_all_compounds_and_edge_cases() -> None:
    assert build_tyre_strategy_chart(pd.DataFrame()) == (None, 0)

    df = pd.DataFrame(
        [
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 1, "compound": "SOFT", "lap_start": 1, "lap_end": 1, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 2, "compound": "MEDIUM", "lap_start": 2, "lap_end": 3, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 3, "compound": "HARD", "lap_start": 4, "lap_end": 6, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 4, "compound": " soft ", "lap_start": 7, "lap_end": 25, "tyre_age_at_start": 2, "is_valid_lap_range": True},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 5, "compound": "INTERMEDIATE", "lap_start": 26, "lap_end": 40, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 6, "compound": "WET", "lap_start": 41, "lap_end": 50, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 7, "compound": None, "lap_start": 51, "lap_end": 57, "tyre_age_at_start": 0, "is_valid_lap_range": True},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 8, "compound": "HARD", "lap_start": 5, "lap_end": 2, "tyre_age_at_start": 0, "is_valid_lap_range": False},
            {"driver_number": 1, "driver_name": "Max VERSTAPPEN", "team_name": "Red Bull Racing", "stint_number": 9, "compound": "HARD", "lap_start": None, "lap_end": 10, "tyre_age_at_start": 0, "is_valid_lap_range": True},
        ]
    )
    fig, excluded = build_tyre_strategy_chart(df)
    assert excluded == 2
    assert fig is not None
    by_compound = {trace.name: trace for trace in fig.data}
    assert set(by_compound.keys()) == {"SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET", "UNKNOWN"}
    # 1-lap SOFT bar gets empty text, 19-lap SOFT bar gets "19L"
    assert list(by_compound["SOFT"].text) == ["", "19L"]
    # 2-lap MEDIUM bar gets empty text
    assert list(by_compound["MEDIUM"].text) == [""]
    # 3-lap HARD bar retains "3L"
    assert list(by_compound["HARD"].text) == ["3L"]
    # Short stints still carry full lap span in hovertemplate
    assert "Laps %{customdata[1]}–%{customdata[2]} (%{x} laps)" in by_compound["SOFT"].hovertemplate


def test_def010_main_entrypoint_resolves_app_package_without_repo_root_on_syspath(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import streamlit as st_mod

    root_str = str(PROJECT_ROOT)
    app_str = str(PROJECT_ROOT / "app")
    filtered_path = [p for p in sys.path if Path(p).resolve() != PROJECT_ROOT.resolve()] if root_str else list(sys.path)
    monkeypatch.setattr(sys, "path", [app_str, *filtered_path])
    monkeypatch.setattr(st_mod, "set_page_config", lambda **kwargs: None)

    ns = runpy.run_path(str(PROJECT_ROOT / "app" / "main.py"), run_name="not_main")
    assert callable(ns["main"])
    assert root_str in sys.path


def test_redesign_plotly_theme_and_html_escaping() -> None:
    """Verify shared dark telemetry chart styling and safe dynamic HTML escaping."""
    fig = go.Figure(go.Bar(x=["A"], y=[1]))
    styled = style_apexline_chart(fig, title="Test Telemetry Chart", height=360)
    assert styled.layout.paper_bgcolor == "rgba(19, 26, 37, 0.72)"
    assert styled.layout.plot_bgcolor == "rgba(8, 10, 15, 0.65)"
    assert styled.layout.height == 360
    assert styled.layout.title.text == "Test Telemetry Chart"

    svg = build_driver_avatar_svg("Driver", "<script>", 7)
    tag = bytes_or_svg_to_img_tag(image_bytes=b"abc", svg_markup=svg, alt_text='Bad"<alt>')
    assert 'alt="Bad&quot;&lt;alt&gt;"' in tag
    assert 'Bad"<alt>' not in tag
    assert "data:image/png;base64," in tag

    from app.components.theme import _render_html
    import streamlit as st_mod

    captured: list[str] = []
    orig_md = st_mod.markdown
    st_mod.markdown = lambda text, **kwargs: captured.append(str(text))
    try:
        _render_html("<div>\n    <div>nested indented</div>\n</div>")
    finally:
        st_mod.markdown = orig_md
    assert captured and "\n" not in captured[0] and "    " not in captured[0]
