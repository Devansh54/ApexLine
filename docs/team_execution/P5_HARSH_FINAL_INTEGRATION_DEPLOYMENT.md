# ApexLine — Phase P5 Execution Specification: Final Integration, QA & Deployment (Harsh)

**Phase:** `P5` — System Integration, Regression, UAT, Deployment & Release Readiness  
**Owner:** **Harsh**  
**Handover Gate:** `G5` / Final Project Release (Approver: **Devansh**)  
**Prerequisite Status:** `P0`, `P1`, `P2`, `P3`, and `P4` are **COMPLETED** (`G2`, `G3`, and `G4` **APPROVED**).  
**Governance Reference:** Read `docs/team_execution/PROJECT_PHASE_TRACKER.md` first before making any changes.

---

> **IMPORTANT STATUS UPDATE — DEF-001 & DEF-002 ALREADY FIXED BY DEVANSH**
>
> The following two defects have already been fixed by **Devansh** and are present on `main`:
> - **DEF-001 – SQL views missing after pipeline execution:** Devansh updated `src/database/pipeline.py` so `run_p2_pipeline()` automatically applies `sql/views.sql` and verifies that all required SQL views exist after loading tables and data.
> - **DEF-002 – Intermediate tyre label contrast:** Devansh updated `app/components/charts.py` by changing the `INTERMEDIATE` compound bar label text colour to dark `#111827` for high contrast against `#39B54A`.
>
> **Mandatory Rules for Harsh Regarding These Fixes:**
> - Treat both fixes as **Devansh's completed work**.
> - **Do NOT reimplement, revert, or overwrite** these fixes in `src/database/pipeline.py` or `app/components/charts.py`.
> - **Verify both fixes** during your P5 integration and regression testing (including fresh-DB view verification and visual/chart label verification).
> - If any new issue or regression is discovered during verification, **document it in `docs/qa/DEFECT_LOG.md` (and `APEXLINE_ISSUES.md`) and route/communicate it to the appropriate component owner** (`Devansh` for P0–P2, `Mansi` for P3, `Nilakshi` for P4).

---

## 8.1 Project Overview & Completed Architecture (P0–P4)

**ApexLine** is an end-to-end Formula 1 Data Analytics Platform covering the **2025 Formula 1 season**, transforming historical OpenF1 race data into structured PostgreSQL tables, validated SQL analytics, and an interactive five-page Streamlit + Plotly application.

### Five-Layer Architecture & Verified Repository Layout
1. **P1 — Extraction (`src/ingestion/`, Devansh — Completed):**
   - `client.py`, `discovery.py`, `storage.py`, `extractor.py`.
   - Captured `25` 2025 meetings (`24` GP meetings + `1` Pre-Season Testing), `123` sessions, and `120/120` race-session OpenF1 API endpoints into local git-ignored snapshots under `data/raw/year=2025/`.
2. **P2 — Transformation, Validation & PostgreSQL 16 (`src/transformation/`, `src/validation/`, `src/database/`, `sql/schema.sql`, Devansh — Completed):**
   - `docker-compose.yml`: Isolated PostgreSQL 16 service (`apexline-postgres`, `127.0.0.1:5433->5432`, volume `apexline_pgdata`).
   - `sql/schema.sql`: 10 relational tables (`meetings: 25`, `sessions: 123`, `drivers: 21`, `teams: 10`, `session_driver_entries: 479`, `race_results: 479`, `pit_stops: 821`, `tyre_stints: 1,318`, `race_weather_summary: 24`, `ingestion_runs`).
3. **P3 — SQL Analytics & Contracts (`sql/views.sql`, `sql/queries.sql`, `src/analytics/`, Mansi — Completed & G3 Approved):**
   - 5 reusable PostgreSQL views (`v_gp_race_sessions`, `v_race_results_analytics`, `v_pit_stops_analytics`, `v_tyre_stints_analytics`, `v_race_weather_analytics`).
   - 26 validated analytical queries (`Q01`–`Q26`) via `src/analytics/query_runner.py`.
   - 14 parameterized Python UI contracts (`src/analytics/contracts.py`) documented in `docs/query_catalogue.md`.
4. **P4 — Streamlit Application (`app/`, Nilakshi — Completed & G4 Approved):**
   - **Entry point:** `app/main.py` (`python -m streamlit run app/main.py`).
   - **Data access:** `app/data_access/database.py` (`@st.cache_resource` `get_engine()`) and `app/data_access/analytics.py` (`@st.cache_data` `run_analytics` and `run_numbered_query`).
   - **Reusable UI components:** `app/components/ui_helpers.py` and `app/components/charts.py`.
   - **Five pages:** `app/pages/season_dashboard.py`, `app/pages/race_explorer.py`, `app/pages/driver_profile.py`, `app/pages/team_comparison.py`, `app/pages/pit_wall.py`.
5. **Existing Configuration & Test Suite:**
   - Environment: `.env.example`, `.gitignore`, `requirements.txt`, `pytest.ini`, `src/config.py`.
   - Current tests (`54 passed` at `G4`):
     - `tests/unit/` (`39` tests): `test_config.py`, `test_openf1_client.py`, `test_discovery.py`, `test_storage_and_extractor.py`, `test_transformation_and_validation.py`, `test_analytics.py`, `test_dashboard_pages.py`.
     - `tests/integration/` (`15` tests): `test_postgres_p2.py`, `test_analytics_p3.py`, `test_streamlit_p4.py`.

---

## Remaining P5 Responsibilities – Harsh

While `DEF-001` and `DEF-002` have been resolved by Devansh, **Harsh retains full responsibility** for independent verification, system integration testing, regression testing, visual/usability/accessibility checks, UAT coordination, performance verification, Docker/deployment validation, and final release documentation/handover. **Devansh retains final Gate `G5` and project release approval authority.**

### A. Final integration and regression testing
- Verify Devansh's two fixes (`DEF-001` and `DEF-002`).
- Rerun targeted tests for both defects (`tests/integration/test_postgres_p2.py` for `DEF-001` and `tests/unit/test_dashboard_pages.py` for `DEF-002`).
- Rerun PostgreSQL and Streamlit integration tests (`tests/integration/test_analytics_p3.py`, `tests/integration/test_streamlit_p4.py`).
- Execute the complete P0–P5 regression suite (`pytest`) including `tests/regression/test_e2e_p5.py`.
- Investigate and document any remaining failures honestly without skipping tests or weakening assertions.
- Verify the complete end-to-end workflow: `OpenF1 → Python ingestion → Pandas → PostgreSQL → SQL analytics → Streamlit`.

### B. Visual application inspection
- Inspect all five Streamlit modules (`Season Dashboard`, `Race Explorer`, `Driver Profile`, `Team Comparison`, `Pit Wall Leaderboards`) in the actual running application (`python -m streamlit run app/main.py`).
- Check layout, navigation, charts, filters, labels, readability, and error states.
- Verify the corrected `INTERMEDIATE` tyre bar label (`#111827` on `#39B54A`) visually.
- Capture actual application screenshots and include/reference them in the QA report (never fabricate screenshots).
- If browser inspection is unavailable in the execution environment, document the limitation honestly and report what was verified via automated `AppTest` / HTTP / Plotly inspection vs. what requires live browser review.

### C. User Acceptance Testing
- Execute all four scenarios already documented in `docs/qa/E2E_AND_UAT_REPORT.md` (`UAT-01` through `UAT-04`).
- Evaluate the application from the **F1 enthusiast**, **motorsport data analyst**, and **general user** perspectives.
- Document steps, expected results, actual results, pass/fail status, and evidence for every scenario.
- Clearly distinguish automated headless `AppTest` checks from actual human UAT execution.
- Arrange or explicitly document any outstanding human UAT sign-off required before Gate `G5`.

### D. Performance verification
- Review the existing cold/warm page-load measurements, SQL `EXPLAIN ANALYZE` timings, filter reruns, and cache-refresh results in `docs/qa/E2E_AND_UAT_REPORT.md`.
- Confirm that the measurements are reproducible and accurately documented with environment details and method.
- Repeat measurements only where necessary (e.g., after configuration changes or on the target demo environment).

### E. Docker and deployment readiness
- Verify `docker-compose.yml` configuration, `apexline-postgres` health checks, `apexline_pgdata` persistent storage, application connectivity, and startup/recovery behaviour (keeping sibling containers `courtiq_postgres` and `pharmasense-db` untouched).
- Review environment-variable handling (`.env.example`, `.gitignore`, no committed `.env` or secrets), recovery, and troubleshooting instructions.
- Complete deployment preparation and configuration documentation (`docs/DEPLOYMENT_GUIDE.md`), ensuring local PostgreSQL (`127.0.0.1:5433`) is never exposed publicly.
- Attempt hosted deployment validation if the required external infrastructure and credentials are available.
- If external hosting credentials/infrastructure are unavailable, retain **`NOT VERIFIED / BLOCKED`** status in the deployment report—do **not** claim public deployment succeeded.

### F. Final documentation and release handover
- Maintain the consolidated defect log (`docs/qa/DEFECT_LOG.md` and `APEXLINE_ISSUES.md`).
- Update the E2E/UAT report (`docs/qa/E2E_AND_UAT_REPORT.md`).
- Update performance and deployment reports (`docs/qa/E2E_AND_UAT_REPORT.md`, `docs/DEPLOYMENT_GUIDE.md`).
- Finalize `README.md` and operating/setup instructions.
- Update the release checklist (`docs/qa/RELEASE_CHECKLIST.md`).
- Update `docs/team_execution/PROJECT_PHASE_TRACKER.md` (`P5` marked `READY FOR REVIEW`) based strictly on verified results.
- Prepare the final P5 handover report with test evidence, screenshots (if captured), commit hashes, outstanding limitations, and release readiness for Devansh's final Gate `G5` decision.

---

## 8.2 Harsh's Exclusive Responsibilities — P5 (Detailed Baseline Reference)

Harsh owns **system integration verification, end-to-end QA, UAT coordination, consolidated defect tracking, deployment packaging, and final release documentation**.

### A. Complete System Integration Verification
Verify the full end-to-end flow without silent skips:
`OpenF1 API / Raw Archive -> Pandas Transformation -> PostgreSQL 16 -> SQL Views & Contracts -> Streamlit UI -> End User`
- Confirm schema (`sql/schema.sql`), views (`sql/views.sql`), curated load (`python -m src.database.pipeline`), SQL analytics (`Q01`–`Q26`), and Streamlit startup (`python -m streamlit run app/main.py`) operate coherently from a clean setup.

### B. End-to-End Testing Plan
Document and verify an end-to-end test suite (`docs/qa/E2E_AND_UAT_REPORT.md` + automated tests under `tests/regression/` or `tests/integration/`) covering:
- Application startup & health endpoint (`/_stcore/health`).
- PostgreSQL connectivity & sidebar health status.
- All 5 pages (`Season Dashboard`, `Race Explorer`, `Driver Profile`, `Team Comparison`, `Pit Wall Leaderboards`).
- Race selection (`Australia`, `Monaco`, `China`), driver selection (including `#30` Liam Lawson / `#22` Yuki Tsunoda mid-season team changes), team multi-select & empty selection, and pit-wall compound/team/race filters.
- Horizontal tyre strategy chart (compound colors + invalid lap-range exclusion banner).
- Empty-result states, simulated DB error states (no secret/DSN leaks), and clean shutdown/restart.

### C. Full Regression Testing
- Run the complete `pytest` suite (`tests/unit/`, `tests/integration/`, and any new `tests/regression/` tests) and record exact commands, durations, and pass/fail counts.
- Verify no P0–P4 regression was introduced.

### D. User Acceptance Testing (UAT)
Create a structured UAT checklist in `docs/qa/E2E_AND_UAT_REPORT.md` evaluating real user journeys for:
1. **Motorsport Enthusiast:** Explore 2025 winners, inspect a Grand Prix's results/tyre strategy/weather, inspect a driver's season.
2. **Data Analyst:** Verify team podiums vs top-10 finishes vs GP points, check stationary `stop_duration_seconds` vs `lane_duration_seconds`, review sample sizes on observational strategy/weather tables.
3. **General / First-Time User:** Navigate across all 5 pages, apply/clear filters, interpret labels/units (`s`, `laps`, `°C`, `%`), and confirm graceful empty/error messages.
- Record for every scenario: `Scenario ID`, `Persona`, `Steps`, `Expected Result`, `Actual Result`, `Status (PASS/FAIL)`, `Defect Ref`.

### E. Accessibility & Usability Review
Inspect and document findings for:
- Text readability, heading hierarchy, and metric unit clarity.
- Colour contrast (especially `HARD` compound bars, team-colour legends, and chart labels — never relying on colour alone).
- Filter/navigation consistency, empty states, and sanitized error messages.

### F. Performance & Stability Testing
Measure and record actual observed timings for:
- Cold vs warm Streamlit page renders across all 5 pages (`AppTest` or live browser/HTTP checks).
- PostgreSQL query execution times (`EXPLAIN ANALYZE` on `Q01`–`Q26` / UI contracts).
- `@st.cache_data` and `@st.cache_resource` effectiveness + manual `"Refresh Cached Data"` reset.

### G. Consolidated Defect Management & Routing
Maintain `docs/qa/DEFECT_LOG.md` with columns:
`Defect ID | Description | Component | Reproduction Steps | Expected | Actual | Severity (Blocker/Critical/High/Medium/Low) | Owner | Status | Fix Commit | Retest Evidence`
- **Strict Ownership Rule:** Harsh **coordinates** testing and logs defects, but **routes component fixes back to the original owner** (`Devansh` for P0–P2, `Mansi` for P3, `Nilakshi` for P4) rather than rewriting their approved code independently unless Devansh explicitly authorizes a release hotfix.

### H. Deployment & Release Preparation
Inspect the application and prepare reproducible deployment artifacts & documentation (`docs/DEPLOYMENT_GUIDE.md`, plus optional `Dockerfile` / `.streamlit/config.toml` if helpful and justified):
- Evaluate a practical Streamlit deployment target (e.g., Streamlit Community Cloud or Dockerized Streamlit + managed PostgreSQL such as Neon/Supabase/RDS).
- Document: build & dependency configuration (`requirements.txt`), database schema + view initialization (`sql/schema.sql`, `sql/views.sql`, `python -m src.database.pipeline`), environment variables (`.env.example`), secrets management (never commit `.env` or production passwords; never expose local `apexline-postgres` publicly), health checks, startup/restart, failure recovery, logs, and rollback plan.
- **Honesty Rule:** If external hosting credentials/accounts are not provided, document the exact deployment prerequisites and verify clean-environment local reproducible startup rather than claiming a live public deployment that did not occur.

### I. Final README & Operating Guide
Harsh owns updating the root `README.md` into the final professional project README once all tests and run instructions are verified:
- Project overview & problem statement.
- Key features across the 5 Streamlit pages.
- Technology stack & architecture summary/diagram.
- Database schema & analytics overview.
- Step-by-step installation, Docker PostgreSQL setup, `.env` configuration, P1/P2/P3 initialization, and `python -m streamlit run app/main.py` launch guide.
- Testing instructions (`pytest`).
- Deployment notes, known limitations (`2025` scope, 9 invalid source stint bounds flagged, observational caveats), and OpenF1 unofficial data-source attribution.
- Screenshots in `assets/screenshots/` **only if actually captured from the running app** — never fabricate screenshots.

### J. Final Release Package
Assemble the release deliverables for Gate `G5` sign-off:
- `docs/qa/E2E_AND_UAT_REPORT.md` (integration, E2E, regression, performance, accessibility, UAT results)
- `docs/qa/DEFECT_LOG.md`
- `docs/DEPLOYMENT_GUIDE.md`
- `docs/qa/RELEASE_CHECKLIST.md`
- Updated `README.md` and `docs/team_execution/PROJECT_PHASE_TRACKER.md`

---

## 8.3 P5 Acceptance Criteria

Phase P5 is complete **only** when all 12 criteria pass:
1. End-to-end data flow (`OpenF1 -> Python -> PostgreSQL -> SQL -> Streamlit`) integrates cleanly.
2. Full regression suite (`P0`–`P4`) passes with 0 failures.
3. End-to-end tests pass across all 5 Streamlit pages and filters.
4. UAT checklist is completed with observed evidence.
5. Zero open Blocker or Critical defects remain.
6. All High defects are resolved or formally accepted by Devansh with documented impact/mitigation.
7. Performance and accessibility/usability checks are completed and documented.
8. Deployment configuration and database-init steps are validated.
9. Clean-environment setup is reproducible from documented steps.
10. Final `README.md` and operating guide are complete and accurate.
11. `docs/qa/RELEASE_CHECKLIST.md` is satisfied.
12. Devansh approves final project release (`G5`).

---

## 8.4 Mandatory AI Stop Instruction

At the end of Phase P5, the AI agent **MUST**:
1. Stop implementation.
2. Run and document all final unit, integration, UI, and regression tests.
3. Update `docs/team_execution/PROJECT_PHASE_TRACKER.md`, marking `P5` as `READY FOR REVIEW` (never `COMPLETED` or `RELEASED` on its own).
4. Prepare the final release report listing all files created/modified, test counts, UAT summary, defect disposition, and deployment readiness/prerequisites.
5. Announce clearly:
   > `YOUR ASSIGNED PHASE IS COMPLETE – READY FOR FINAL PROJECT REVIEW.`
6. State explicitly and stop:
   > `STOP: Await final release approval from Devansh.`
