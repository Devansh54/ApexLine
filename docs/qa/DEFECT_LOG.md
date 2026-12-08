# ApexLine — Consolidated Defect Log (P5 QA)

**Coordinator:** Harsh (P5 QA & Release Lead)  
**Routing Rule:** Component defects are logged here and routed to their original owner (`Devansh` for P0–P2, `Mansi` for P3, `Nilakshi` for P4).

| Defect ID | Description | Component | Reproduction Steps | Expected Result | Actual Result | Severity | Owner | Status | Resolution / Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DEF-001** | SQL views missing after fresh `src.database.pipeline` execution | `src/database/pipeline.py` (`sql/views.sql`) | Create empty PostgreSQL DB and run `python -m src.database.pipeline`. | All 10 tables and 5 `v_*` views exist after pipeline completes. | Only 10 tables existed (`views: []`); `engine.dispose()` also missing. | **High** | Devansh (fixed under P5 authorization) | **Resolved** | Invoked `apply_views(engine=engine)` in `run_p2_pipeline()`, added view check + `engine.dispose()`. Verified by `test_def001_fresh_database_pipeline_creates_tables_and_views_idempotently` (`4 passed` in `test_postgres_p2.py`). |
| **DEF-002** | Poor text contrast on `INTERMEDIATE` tyre strategy bar labels | `app/components/charts.py` | Render Race Explorer Tyre Strategy chart for Round 1 (`9693`). | Dark readable text on `#39B54A` green bars (`>= 4.5:1` contrast). | Used `#FFFFFF` text on `#39B54A` (`~2.49:1` contrast). | **Low** | Nilakshi (fixed under P5 authorization) | **Resolved** | Updated `text_color` to `#111827` (`~7.20:1` contrast) for `INTERMEDIATE`. Verified by `test_tyre_strategy_chart_builds_horizontal_bars_and_excludes_invalid_ranges` and live Round 1 Plotly inspection (`85` bars). |
| **DEF-003** | Earlier integration test run failed when executed against uninitialized/unpopulated DB | Test Environment / Setup | Run `pytest tests/integration` without running `python -m src.database.pipeline` or starting `apexline-postgres`. | Run against healthy PostgreSQL 16 loaded with 2025 data. | 10 integration tests failed due to missing 2025 dataset / views. | **Medium** | Harsh / Ops | **Resolved (Env)** | Started `apexline-postgres`, executed `python -m src.database.pipeline`, integrated `DEF-001` fix, and verified 100% pass rate on all integration tests. |

**Summary:** `0` Open Blocker, `0` Open Critical, `0` Open High defects.
