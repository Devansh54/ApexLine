# ApexLine — E2E Integration, Regression, UAT, Performance & Usability Report (P5)

**Phase:** `P5` — System Integration, QA & Release Verification  
**QA Coordinator:** Harsh  
**Date:** 2026-12-08  
**Environment:** Windows 11, Python 3.12.10, PostgreSQL 16.16 (`apexline-postgres` on `127.0.0.1:5433`), Streamlit 1.56.0, Plotly 6.7.0

---

## 1. End-to-End System Integration Verification

Verified full data pipeline integrity across all 5 architectural layers:
1. **OpenF1 Raw Archive (`P1`):** `data/raw/year=2025/` holds `25` meetings, `123` sessions, `120/120` race endpoint snapshots (`0` failed).
2. **Transformation & Validation (`P2`):** `transform_raw_season()` + `validate_transformed_dataset()` processed `479` results, `821` pit records, `1,318` stints, and `24` weather summaries (`0` rejected, `9` invalid-lap-range stints explicitly flagged via `is_valid_lap_range = FALSE`).
3. **PostgreSQL 16 Database (`P2` + `DEF-001` Fix):** `python -m src.database.pipeline` creates 10 tables, loads curated 2025 data idempotently, applies all 5 `sql/views.sql` views automatically, and verifies view presence.
4. **SQL Analytics (`P3`):** All 26 queries (`Q01`–`Q26`) and 14 contracts execute against PostgreSQL (`0.056 ms`–`3.018 ms` per `EXPLAIN ANALYZE`).
5. **Streamlit UI (`P4` + `DEF-002` Fix):** Automated `AppTest` + live HTTP (`http://127.0.0.1:8505/_stcore/health` -> `200 ok`) verified UI metrics match PostgreSQL ground truth (`test_p5_full_pipeline_to_ui_reconciliation`).

---

## 2. Earlier 10 Integration-Test Failure Investigation & Full Regression Report

### Investigation of Earlier Failures
Previously reported integration failures occurred when `tests/integration/` executed against a PostgreSQL instance lacking the loaded 2025 dataset and/or lacking applied SQL views (`DEF-001`). After starting `apexline-postgres`, running `python -m src.database.pipeline` (with `DEF-001` integrated), and re-running the full suite, **0 failures** remain across all P0–P5 tests.

### Final Regression Execution (`pytest`)
- **Command:** `pytest`
- **Observed Result:** **57 passed, 0 failed, 0 skipped** (`39` unit tests in `tests/unit/`, `16` integration tests in `tests/integration/`, `2` E2E/performance regression tests in `tests/regression/`).
- **P0–P1 Unit Regression:** `test_config.py`, `test_openf1_client.py`, `test_discovery.py`, `test_storage_and_extractor.py` (`14 passed`)
- **P2 Unit & DB Integration:** `test_transformation_and_validation.py`, `test_postgres_p2.py` (including `DEF-001` fresh-DB test) (`12 passed`)
- **P3 Analytics Unit & Integration:** `test_analytics.py`, `test_analytics_p3.py` (`Q01`–`Q26`, 14 contracts, `EXPLAIN ANALYZE`) (`18 passed`)
- **P4 UI Unit & AppTest Integration:** `test_dashboard_pages.py` (including `DEF-002` contrast test), `test_streamlit_p4.py` (`11 passed`)
- **P5 E2E & Performance Regression:** `tests/regression/test_e2e_p5.py` (`2 passed`)

---

## 3. UAT Scenarios & Verification Status

> **Human UAT & Browser Notice:** Automated headless `AppTest`, live HTTP (`200 ok`), and Plotly figure inspections passed for all 4 scenarios below. Live Chrome DevTools visual inspection & screenshot capture could not execute because Chrome remote debugging (`DevToolsActivePort`) was not active on the host. **Formal human UAT sign-off by actual end users / Devansh remains pending.**

| Scenario | Persona | Flow Verified | Expected Result | Observed Result (Automated AppTest + Live DB) | Automated Status | Human UAT Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UAT-01** | F1 Enthusiast | Season Dashboard → Race Explorer (Round 1 Australian GP) | `24` races, `4` winners, `821` pit records; Australia GP shows classification, `82` pit records (`34` stationary), weather (`Rain Observed`), and horizontal tyre strategy chart with 5 invalid stints warned. | Metrics matched (`24`, `4`, `821`, `1.800 s`); Australia invalid-stint warning shown; Plotly chart built `85` `INTERMEDIATE` horizontal bars with `#111827` dark text (`DEF-002`). | **PASS** | Pending human walkthrough |
| **UAT-02** | Data Analyst | Driver Profile (`#30` Liam Lawson) & Team Comparison | Driver `#30` shows `Teams Raced For = 2` and mid-season transfer notice; Team Comparison separates `Top-10 Finishes` from `GP Points` across all `10` teams and supports empty/subset selection. | Driver `#30` rendered `Teams Raced For = 2` + `Red Bull Racing, Racing Bulls` info callout; Team Comparison rendered 10 teams, empty-selection prompt, and 2-team filter cleanly. | **PASS** | Pending human walkthrough |
| **UAT-03** | Data Analyst | Pit Wall Leaderboards (Filters & Observational Context) | Filters for Race, Team, Driver, Compound work without mixing `stop_duration_seconds` and `lane_duration_seconds`; Strategy/Weather tab displays sample counts and non-causal caveats. | `McLaren` + `HARD` filter ran without errors; `Q21`, `Q25`, `Q26` tables rendered with sample counts and observational captions. | **PASS** | Pending human walkthrough |
| **UAT-04** | General User | Navigation, Empty States & DB Error Handling | Invalid/empty filter returns clean info state; DB outage shows friendly error without exposing credentials/DSNs. | Empty filter returned info notice; simulated DB error rendered `st.error` referencing `apexline-postgres` with secret string redacted. | **PASS** | Pending human walkthrough |

---

## 4. Usability & Accessibility Review

- **Contrast (`DEF-002` Fixed):** `INTERMEDIATE` (`#39B54A`) bar labels updated from `#FFFFFF` (`2.49:1`) to `#111827` (`7.20:1`, WCAG AAA). `MEDIUM` (`#F5C518`) and `HARD` (`#D1D5DB`) already use `#111827`; `SOFT` (`#E80020`, `4.66:1`) and `WET` (`#0072CE`, `4.97:1`) use `#FFFFFF`.
- **Colour Independence:** Team charts include explicit `team_name` labels, axis titles, and legends rather than relying on `team_colour` alone.
- **Units & Clarity:** Durations labeled in `seconds` (`s`), temperatures in `°C`, humidity in `%`, stint lengths in `laps`; stationary `stop_duration_seconds` separated from `lane_duration_seconds`; observational disclaimers included on Strategy & Weather views.
- **Error & Empty States:** All 5 pages sanitize DB errors (`render_friendly_db_error`) and render explicit `st.info` / `st.warning` states for empty selections or filtered results.
- **Limitation:** Full interactive browser keyboard/responsive viewport inspection remains pending until a live browser session (Chrome DevTools or human user) inspects the running app.

---

## 5. Performance Measurements (Observed)

Measured via `AppTest` against live `apexline-postgres` (`127.0.0.1:5433`) after clearing `@st.cache_data`:

| Target | Cold Render (ms) | Warm Cached Render (ms) | Notes |
| :--- | ---: | ---: | :--- |
| `app/main.py` (Entrypoint) | 1,252.5 | 75.3 | Includes `get_database_status()` + initial sidebar render |
| `Season Dashboard` | 31.9 | 30.6 | Cached `get_season_summary` + `get_season_winners` |
| `Race Explorer` | 155.0 | 113.5 | Includes 4 race data contracts + horizontal Plotly chart |
| `Driver Profile` | 77.0 | 48.3 | Includes driver KPIs + position trend + points bar chart |
| `Team Comparison` | 126.3 | 114.6 | 10-team table + 4 Plotly charts |
| `Pit Wall Leaderboards` | 130.1 | 80.8 | 3 leaderboards + `Q21`/`Q25`/`Q26` observational tables |
| Race Multiselect Filter | — | 101.5 | Interactive `McLaren` filter rerun |
| Cache Refresh Button | — | 72.2 | `st.cache_data.clear()` + `st.rerun()` |

- **PostgreSQL Query Latency (`EXPLAIN ANALYZE` across `Q01`–`Q26`):** `0.056 ms` min (`Q04`) to `3.018 ms` max (`Q21`), all well below the `3,000 ms` interactive target.
