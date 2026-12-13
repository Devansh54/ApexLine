# ApexLine — Outstanding Issues & Verification Record

**Maintained By:** Harsh (P5 QA & Release Lead) / Reconciled by Devansh Final Verification  
**Last Updated:** 2026-12-10

---

## DEF-001 — SQL Views Missing After Pipeline Execution

- **Affected File:** `src/database/pipeline.py` (related: `sql/views.sql`, `src/analytics/query_runner.py`)
- **Severity:** High
- **Component Owner:** Devansh (P2 Database Pipeline)
- **Status:** **RESOLVED & VERIFIED**

### Root Cause
`run_p2_pipeline()` in `src/database/pipeline.py` executed `apply_schema(engine)` and `load_transformed_dataset(engine, ...)`, but never applied `sql/views.sql` and did not dispose its SQLAlchemy engine in a `finally` block. On a fresh database setup, the 10 base tables existed and were populated, while the 5 required analytical views (`v_gp_race_sessions`, `v_race_results_analytics`, `v_pit_stops_analytics`, `v_tyre_stints_analytics`, `v_race_weather_analytics`) were absent, causing Season Dashboard and all view-backed queries to fail.

### Fix Applied
- Imported and invoked existing `apply_views(engine=engine)` from `src/analytics/query_runner.py` directly inside `run_p2_pipeline()` after `load_transformed_dataset()` (avoiding any duplicated view-execution logic).
- Added explicit verification checking `EXPECTED_SQL_VIEWS.issubset(inspect(engine).get_view_names())` and raising `RuntimeError` if any view is missing.
- Wrapped engine usage in `try ... finally: engine.dispose()`, and updated `main()` to log errors and return exit code `1` on failure.

### Verification Evidence
- **Targeted Isolated Fresh-DB Test:** `tests/integration/test_postgres_p2.py::test_def001_fresh_database_pipeline_creates_tables_and_views_idempotently` created a clean temporary PostgreSQL 16 database (`apexline_test_fresh_p5`), executed `run_p2_pipeline()` **twice**, verified all 10 tables (`race_results=479`, `pit_stops=821`, `tyre_stints=1318`) and all 5 SQL views exist, confirmed `get_season_summary()` (`total_races=24`) and `get_season_winners()` (`24` rows) succeed without error, and dropped the temporary DB.
- **Normal Pipeline Verification:** `python -m src.database.pipeline` executed cleanly against `apexline` (`views_verified` recorded in `data/processed/p2_load_report.json`).

---

## DEF-002 — Poor Label Contrast on `INTERMEDIATE` Tyre Compound Bars

- **Affected File:** `app/components/charts.py`
- **Severity:** Low
- **Component Owner:** Nilakshi (P4 Streamlit UI)
- **Status:** **RESOLVED & VERIFIED**

### Root Cause
In `build_tyre_strategy_chart()` (`app/components/charts.py`), bar text labels used `#111827` only for `{"HARD", "MEDIUM"}` and fell back to `#FFFFFF` for `INTERMEDIATE` (`#39B54A` bright green). White text on `#39B54A` yields a WCAG contrast ratio of `~2.66:1` (below the `4.5:1` AA threshold).

### Fix Applied
- Updated `app/components/charts.py` to include `"INTERMEDIATE"` in the dark-label set:
  `text_color = "#111827" if compound in {"HARD", "MEDIUM", "INTERMEDIATE"} else "#FFFFFF"`
- `#111827` text on `#39B54A` yields a `~6.66:1` WCAG AA contrast ratio while keeping `SOFT` (`#E80020`) and `WET` (`#0072CE`) with `#FFFFFF` text and preserving all chart layouts and colours.

### Verification Evidence
- **Unit Test:** `tests/unit/test_dashboard_pages.py::test_tyre_strategy_chart_builds_horizontal_bars_and_excludes_invalid_ranges` asserts `INTERMEDIATE` trace uses `textfont.color == "#111827"`, `SOFT` uses `"#FFFFFF"`, and `MEDIUM`/`HARD` use `"#111827"`.
- **Live Data Plotly Inspection:** Inspected `build_tyre_strategy_chart()` on Round 1 Australian Grand Prix (`session_key=9693`): confirmed 85 `INTERMEDIATE` bars render with `bg=#39B54A` and `textfont=#111827`.
- **Note on Browser Screenshot:** Visual confirmation on populated data (`02_race_australia_tyre.png`) was captured in Harsh's Linux Chromium 158 QA run and merged in PR #4.

---

## DEF-004 — Wrong contrast figures in QA documents
- **Severity:** Low | **Owner:** Harsh | **Status:** **RESOLVED & MERGED** (`92da3dc` / PR #4 merge `abb2849`)
- Corrected `2.49:1` to `2.66:1`, `7.20:1` to `6.66:1`, and removed the inaccurate "WCAG AAA" claim (`6.66:1` meets WCAG AA `>= 4.5:1`, below AAA `7.0:1`).

## DEF-005 — Performance test previously passed without season data
- **Severity:** Low | **Owner:** Harsh | **Status:** **RESOLVED & VERIFIED**
- Fixed in `tests/regression/test_e2e_p5.py`: `_require_populated_season_for_perf()` checks PostgreSQL reachability and enforces `v_gp_race_sessions=24`, `v_race_results_analytics=479`, `v_pit_stops_analytics=821`, failing explicitly on empty or unavailable databases.
- `test_p5_all_pages_cold_and_warm_cache_performance` clears Streamlit caches prior to each cold render, validates populated metrics, prints the tested runtime environment, and is guarded by `test_def005_performance_guard_rejects_empty_and_unavailable_db` (`3 passed` in `test_e2e_p5.py`).

## Findings from the populated-data & final verification runs (2026-12-09 to 2026-12-10)
Full defect details, owners, and regression evidence are tracked in `docs/qa/DEFECT_LOG.md` and `docs/qa/FINAL_ACCEPTANCE_REPORT.md`:
- **DEF-006** (Low, Nilakshi — **RESOLVED & VERIFIED**): hardened `load_driver_headshot_bytes()` in `app/components/ui_helpers.py` (`https://media.formula1.com` allowlist, embedded credential/non-443/raw-IP rejection, `socket.getaddrinfo()` public-IP precheck with residual DNS-rebinding TOCTOU limitation documented in `docs/qa/FINAL_ACCEPTANCE_REPORT.md` Section 3.3, `_RestrictedRedirectHandler` `<=3` hops, `512 KiB` streaming limit, `2048×2048` + `DecompressionBombWarning` checks, `@st.cache_data(ttl=3600, max_entries=64)`) + `build_driver_avatar_svg()` SVG badge fallback (`driver_profile.py`); `20/20` real headshots `HTTP 200` and `17+` unit/Chrome checks pass.
- **DEF-007** (Low, Devansh — **RESOLVED & VERIFIED**): declared direct `Pillow>=11.0,<14.0` in `requirements.txt` and pinned all 44 resolved packages in Python 3.12 `constraints.txt` (`streamlit==1.68.0`, `plotly==6.9.0`, `pandas==3.1.2`, `pillow==13.0.0`, `SQLAlchemy==2.1.10`, `psycopg==3.3.10`, `pytest==9.2.0`), verified via clean venv (`pip check` clean, `pip-audit` `0` CVEs, `77/77` tests pass twice).
- **DEF-008** (Low, Nilakshi — **RESOLVED & VERIFIED**): replaced snake_case SQL headings across all Pit Wall tables and Q21/Q25/Q26 summaries (`app/components/ui_helpers.py` & `app/pages/pit_wall.py`), hiding internal `band_order` while preserving values and observational caveats.
- **DEF-009** (Low, Nilakshi — **RESOLVED & VERIFIED**): updated `build_tyre_strategy_chart()` (`app/components/charts.py`) so bar labels render only for `stint_laps >= 3` while keeping full lap details in hover tooltips.
- **DEF-010** (Medium, Devansh / Nilakshi — **RESOLVED & VERIFIED**): added idempotent `_PROJECT_ROOT` `sys.path` setup before `from app...` in `app/main.py`; both `streamlit run app/main.py` and `python -m streamlit run app/main.py` start cleanly (`200 ok`) and pass `test_def010_*`.
- **DEF-011** (Low, Devansh — **RESOLVED / MITIGATED & VERIFIED**): disposable `docker-compose.override.yml` (`apexline-postgres-final-qa`, `apexline_pgdata_final_qa`, `127.0.0.1:5543`) verified end-to-end (`DOCKER_FRESH_CLONE_VERIFICATION.md` & `test_def011_*`).
- **DEF-012** (Low, Devansh — **RESOLVED & VERIFIED**): isolated `DB_HOST` and `DB_PORT` with `monkeypatch.delenv` + added `test_def012_settings_env_isolation_across_dotenv_and_process_env` in `tests/unit/test_transformation_and_validation.py`.

**`0` open defects remain (`77 of 77` tests passed twice on historical P5 baseline `efc7957`, and `78 of 78` tests passed on PR #5 `devansh-final-verification` + `axe-core` WCAG AA audit against disposable PostgreSQL 16; PR #5 merged into `main` at `bda5c8c`, PR #6 merged at `fbaf631`; live Render deployment `https://apexline-zjlr.onrender.com` verified post-merge `HTTP 200 ok` on `/_stcore/health` and all 5 pages; Neon PG 18.7 `apexline_app` least-privilege audit confirmed `2026-12-13` via `neondb_owner` SQL Editor session; pre- and post-merge AI-assisted simulated UAT passed in [`docs/qa/SIMULATED_UAT_REPORT.md`](docs/qa/SIMULATED_UAT_REPORT.md) and [`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`](docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md)). Project-owner human UAT (`28/28 PASS`) and Gate `G5` were approved by Devansh Sharma on `2026-12-13` (`P5` COMPLETED).**
