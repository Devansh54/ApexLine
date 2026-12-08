# ApexLine — Outstanding Issues & Verification Record

**Maintained By:** Harsh (P5 QA & Release Lead)  
**Last Updated:** 2026-12-08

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
In `build_tyre_strategy_chart()` (`app/components/charts.py`), bar text labels used `#111827` only for `{"HARD", "MEDIUM"}` and fell back to `#FFFFFF` for `INTERMEDIATE` (`#39B54A` bright green). White text on `#39B54A` yields a WCAG contrast ratio of `~2.49:1` (below the `4.5:1` AA threshold).

### Fix Applied
- Updated `app/components/charts.py` to include `"INTERMEDIATE"` in the dark-label set:
  `text_color = "#111827" if compound in {"HARD", "MEDIUM", "INTERMEDIATE"} else "#FFFFFF"`
- `#111827` text on `#39B54A` yields a `~7.20:1` WCAG AAA contrast ratio while keeping `SOFT` (`#E80020`) and `WET` (`#0072CE`) with `#FFFFFF` text and preserving all chart layouts and colours.

### Verification Evidence
- **Unit Test:** `tests/unit/test_dashboard_pages.py::test_tyre_strategy_chart_builds_horizontal_bars_and_excludes_invalid_ranges` asserts `INTERMEDIATE` trace uses `textfont.color == "#111827"`, `SOFT` uses `"#FFFFFF"`, and `MEDIUM`/`HARD` use `"#111827"`.
- **Live Data Plotly Inspection:** Inspected `build_tyre_strategy_chart()` on Round 1 Australian Grand Prix (`session_key=9693`): confirmed 85 `INTERMEDIATE` bars render with `bg=#39B54A` and `textfont=#111827`.
- **Note on Browser Screenshot:** Live Chrome DevTools visual inspection was blocked because Chrome remote debugging (`DevToolsActivePort`) was not running on the host.
