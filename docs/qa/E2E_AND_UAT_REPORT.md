# ApexLine — E2E Integration, Regression, UAT, Performance & Usability Report (P5)

**Phase:** `P5` — System Integration, QA & Release Verification  
**QA Coordinator:** Harsh  
**Date:** 2026-12-08 (historical baseline Sections 1–7); updated through 2026-12-10 (historical Sections 8–10; **final PR #5 state in Section 11** and `docs/qa/FINAL_ACCEPTANCE_REPORT.md`)
**Environment:** Windows 11, Python 3.12.10, PostgreSQL 16.16 (`apexline-postgres` on `127.0.0.1:5433`), Streamlit 1.56.0, Plotly 6.7.0

> **Reading Note:** Sections **1–10** preserve dated historical verification milestones chronologically (`57/57` -> `55/67` -> `67/67` -> `68/68` tests). **Section 11** (and `docs/qa/FINAL_ACCEPTANCE_REPORT.md`) records the final verified PR #5 baseline (`77/77` tests on commit `efc7957`).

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

> **UAT status: COMPLETE — AI-ASSISTED SIMULATED UAT AND PROJECT-OWNER HUMAN UAT PASSED.** Automated `AppTest` and Playwright simulated UAT results ([`docs/qa/SIMULATED_UAT_REPORT.md`](SIMULATED_UAT_REPORT.md) pre-merge; [`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`](POST_MERGE_SIMULATED_UAT_REPORT.md) post-merge live `main`, `28/28` steps) remain distinct from **project-owner human UAT**, which was completed by **Devansh Sharma** on `2026-12-13` (`28/28 PASS`, zero issues reported; see Section 7.3 & Section 14).

> **Historical Note (`2026-12-08` AppTest Pass):** During the initial `2026-12-08` run below, `AppTest`, live HTTP (`200 ok`), and Plotly checks passed before live Chrome Playwright screenshots and project-owner human UAT (`2026-12-13`) were later completed.

| Scenario | Persona | Flow Verified | Expected Result | Observed Result (Automated AppTest + Live DB) | Automated Status | Human UAT Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UAT-01** | F1 Enthusiast | Season Dashboard → Race Explorer (Round 1 Australian GP) | `24` races, `4` winners, `821` pit records; Australia GP shows classification, `82` pit records (`34` stationary), weather (`Rain Observed`), and horizontal tyre strategy chart with 5 invalid stints warned. | Metrics matched (`24`, `4`, `821`, `1.800 s`); Australia invalid-stint warning shown; Plotly chart built `85` `INTERMEDIATE` horizontal bars with `#111827` dark text (`DEF-002`). | **PASS** | **PASS — Project-owner human UAT completed (`9/9`, `2026-12-13`)** |
| **UAT-02** | Data Analyst | Driver Profile (`#30` Liam Lawson) & Team Comparison | Driver `#30` shows `Teams Raced For = 2` and mid-season transfer notice; Team Comparison separates `Top-10 Finishes` from `GP Points` across all `10` teams and supports empty/subset selection. | Driver `#30` rendered `Teams Raced For = 2` + `Red Bull Racing, Racing Bulls` info callout; Team Comparison rendered 10 teams, empty-selection prompt, and 2-team filter cleanly. | **PASS** | **PASS — Project-owner human UAT completed (`6/6`, `2026-12-13`)** |
| **UAT-03** | Data Analyst | Pit Wall Leaderboards (Filters & Observational Context) | Filters for Race, Team, Driver, Compound work without mixing `stop_duration_seconds` and `lane_duration_seconds`; Strategy/Weather tab displays sample counts and non-causal caveats. | `McLaren` + `HARD` filter ran without errors; `Q21`, `Q25`, `Q26` tables rendered with sample counts and observational captions. | **PASS** | **PASS — Project-owner human UAT completed (`6/6`, `2026-12-13`)** |
| **UAT-04** | General User | Navigation, Empty States & DB Error Handling | Invalid/empty filter returns clean info state; DB outage shows friendly error without exposing credentials/DSNs. | Empty filter returned info notice; simulated DB error rendered `st.error` referencing `apexline-postgres` with secret string redacted. | **PASS** | **PASS — Project-owner human UAT completed (`7/7`, `2026-12-13`)** |

---

## 4. Usability & Accessibility Review

- **Contrast (`DEF-002` Fixed):** `INTERMEDIATE` (`#39B54A`) bar labels updated from `#FFFFFF` (`2.66:1`) to `#111827` (`6.66:1`, WCAG AA). `MEDIUM` (`#F5C518`) and `HARD` (`#D1D5DB`) already use `#111827`; `SOFT` (`#E80020`, `4.72:1`) and `WET` (`#0072CE`, `4.89:1`) use `#FFFFFF`.
- **Colour Independence:** Team charts include explicit `team_name` labels, axis titles, and legends rather than relying on `team_colour` alone.
- **Units & Clarity:** Durations labeled in `seconds` (`s`), temperatures in `°C`, humidity in `%`, stint lengths in `laps`; stationary `stop_duration_seconds` separated from `lane_duration_seconds`; observational disclaimers included on Strategy & Weather views.
- **Error & Empty States:** All 5 pages sanitize DB errors (`render_friendly_db_error`) and render explicit `st.info` / `st.warning` states for empty selections or filtered results.
- **Historical Limitation (`2026-12-08` Baseline):** Interactive browser keyboard and responsive viewport inspection was pending Chrome DevTools availability on `2026-12-08`; subsequently verified via headless Chrome Playwright, `axe-core` WCAG AA / keyboard `Tab` focus audits (`Sections 11–13`), and project-owner human UAT (`Section 14`, `2026-12-13`). *(Dedicated assistive screen-reader AT testing remains an explicit non-blocking limitation.)*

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

---

## 6. Second-environment check (Linux, no 2025 data), 2026-12-08

Run by an AI assistant for Harsh: Python 3.12.3, native PostgreSQL 16, schema and views applied, no season data (OpenF1 unreachable). Commit `0b4763a` plus `tests/regression/test_p5_resilience.py`.

- `pytest`: **12 failed, 55 passed**. The failures need the 2025 data, so sections 1, 2 and 5 are **not reproduced** here.
- DEF-001: the pipeline's schema and view steps created all 5 views on a new database, twice (data steps stubbed).
- DEF-002: `tests/unit/test_dashboard_pages.py` passed (6 tests). Not checked visually.
- All 5 pages: no uncaught exception on an empty database; with the database down, an error is shown without the test password.
- `test_p5_all_pages_cold_and_warm_cache_performance` does not assert that data is present, so a pass alone does not show timings with data.
- Contrast ratios in the QA documents were recalculated and corrected (INTERMEDIATE: 6.66:1, meets AA, not AAA).
- `/_stcore/health` (`ok`, 200) and clean stop, twice. This only shows the Streamlit server is up; page rendering was checked separately (7.2). `pip check`: no broken requirements.
- Static review: `docker-compose.yml` binds PostgreSQL to `127.0.0.1` only, uses the named volume `apexline_pgdata`, has a `pg_isready` healthcheck and requires `DB_PASSWORD`. No `.env`, key or credential file is tracked in git.
- Docker itself, hosted deployment, browser inspection and human UAT: not verified (no Docker, browser or hosting credentials here).


---

## 7. Evidence log for the remaining P5 actions (2026-12-08)

### 7.1 What was and was not used (clarification)
- **PostgreSQL:** a native PostgreSQL 16 server on port 5433 was used in the Linux run. **Docker Compose was not used and no `apexline-postgres` container was started.** "Local startup" in earlier wording means the Streamlit app against that native server.
- Docker was not available there (`docker: command not found`). Compose start-up, the named volume, container restart and the container health check are **not verified** in that run. The Windows run reported using `apexline-postgres`.
- A fresh-clone run of the README has **not been done**.

### 7.2 Browser inspection (partial)
A real headless Chrome 158 (npm `@sparticuz/chromium` with `puppeteer-core`) opened the running app, started with `python -m streamlit run app/main.py`. Without 2025 data, only two states could be inspected. Screenshots are in `assets/screenshots/qa-no-data/` (viewport captures, 1400x900).

| Evidence | Files | Observed |
|---|---|---|
| Empty database (schema and views, no rows), all 5 pages reached via sidebar clicks | `empty-db_1…5_*.png` | Every page renders. Titles, filters and sidebar "Database connected" appear. Zero counts and clear info messages ("No race winner records are available.", "No stationary pit-stop records match the selected filters.", etc.). No error popup. |
| Database unreachable (wrong URL and password), all 5 pages | `db-down_1…5_*.png` | Each page shows a friendly "Unable to load … from PostgreSQL" message. No credentials or DSN visible. |
| `INTERMEDIATE` label (DEF-002) | `synthetic_chart_in_streamlit_long_names.png`, `synthetic_intermediate_label_check.png` | **Synthetic stints** (not 2025 data) passed to the app's own `build_tyre_strategy_chart` and shown in Streamlit. Dark text on the green bars is clearly readable; SOFT and WET keep white text. Long driver names were not clipped. |

**Not verified (needs the 2025 data):** populated pages, filters (race, team, driver, compound), the real Australia/Monaco/China charts, and the invalid-stint banner. The `INTERMEDIATE` check used synthetic input, so it confirms the fix works but not how it looks on real races.

Notes: browser console showed a blocked telemetry request (`data.streamlit.io`, sandbox network) and 404s on `_stcore/health` and `host-config` when a page was opened by direct URL; neither affected rendering. Full-page captures clip the sidebar edge in headless Chrome, so viewport captures were used. Starting with bare `streamlit run app/main.py` fails with `ModuleNotFoundError: No module named 'app'`; the documented `python -m streamlit run app/main.py` works.

### 7.3 Project-Owner Human UAT Sign-off (Completed `2026-12-13`; see [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md))

| Scenario | Tester | Attestation date | Result |
|---|---|---|---|
| UAT-01 | Devansh Sharma | 2026-12-13 | PASS — 9/9 |
| UAT-02 | Devansh Sharma | 2026-12-13 | PASS — 6/6 |
| UAT-03 | Devansh Sharma | 2026-12-13 | PASS — 6/6 |
| UAT-04 | Devansh Sharma | 2026-12-13 | PASS — 7/7 |

- **Overall Human UAT Result:** **`28 / 28 PASS`** — attested by project owner **Devansh Sharma** (`2026-12-13`, zero defects or acceptance-blocking issues reported; application accepted for all tested scenarios).
- **Evidence Qualification:** The recorded date (`2026-12-13`) is the date of the project owner's closeout attestation, not an independently captured per-scenario execution timestamp; exact browser/device metadata and separate human-captured screenshots were not supplied. Supporting automated captures remain stored separately in [`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`](POST_MERGE_SIMULATED_UAT_REPORT.md).

### 7.4 Performance
Section 5 figures come from the Windows run and were **not reproduced**. Run count and method are not recorded there. Re-run (or state that they stand) on the demo machine with the data loaded.

### 7.5 Hosted deployment
`NOT VERIFIED / BLOCKED`. Needs: a hosting account, a managed PostgreSQL URL, and Streamlit secrets. None were available.

### 7.6 Data and GitHub
The OpenF1 API (`api.openf1.org`) and `github.com` push access were not reachable/authorised from the Linux environment, so the 2025 data was not loaded and nothing was pushed.


---

## 8. Independent reproduction with the supplied 2025 dataset (Linux, native PostgreSQL 16, no Docker, 2026-12-09)

Run by an AI assistant for Harsh. **Environment:** Linux 6.18 (1 CPU, 4 GB RAM), Python 3.12.3, native PostgreSQL 16 (UTF8) on port 5433, **Docker not used**. Resolved packages: Streamlit 1.68.0, Plotly 6.9.0, pandas 3.1.2, SQLAlchemy 2.1.10, psycopg 3.3.10 (the Windows run used Streamlit 1.56.0 and Plotly 6.7.0; `requirements.txt` only gives ranges). Commit `0b4763a` plus the patch in this change.

### 8.1 Dataset
| Check | Result |
|---|---|
| Archive | `apexline_raw_2025.zip`, SHA-256 `37a2bd1de2c10afdfbb159727b07529ecf58056fd3f27d81aaa4d87bcdf38f45` (no reference hash was supplied, so integrity is not compared) |
| Extracted to | `data/raw/year=2025/` (no nested folder), Git-ignored |
| Files | 125 (expected 125); 24 session folders; 2,176,472 bytes |
| Raw records | drivers 479, results 479, pit 821, stints 1,318, weather 3,760 (all as expected) |

### 8.2 Pipeline and database
Command: `python -m src.database.pipeline` (about 9.7 s, exit 0; it applied the schema, loaded the data and applied the views).

| Table | Rows | Expected |
|---|---:|---:|
| meetings | 25 | 25 |
| sessions | 123 | 123 |
| drivers | 21 | 21 |
| teams | 10 | 10 |
| session_driver_entries | 479 | 479 |
| race_results | 479 | 479 |
| pit_stops | 821 | 821 |
| tyre_stints | 1,318 | 1,318 |
| race_weather_summary | 24 | 24 |

All 5 views present: `v_gp_race_sessions`, `v_pit_stops_analytics`, `v_race_results_analytics`, `v_race_weather_analytics`, `v_tyre_stints_analytics`. **DEF-001 verified on real data.**

### 8.3 Regression
- `python -m pytest --collect-only`: **67 tests collected**.
- `python -m pytest`: **67 passed, 0 failed, 0 skipped** in 11.0 s (12.2 s wall). This includes the 10 resilience tests. (One `ERROR` log line in the output comes from an intentional simulated-failure test.)
- Targeted: `test_def001_fresh_database_pipeline_creates_tables_and_views_idempotently`, `test_tyre_strategy_chart_builds_horizontal_bars_and_excludes_invalid_ranges` and `test_q16_to_q22_pit_stop_and_tyre_strategy_queries` passed; integration plus regression plus dashboard unit subset: 34 passed.
- The 12 failures seen earlier without data are **confirmed data-related**: all pass once the dataset is loaded.

### 8.4 Browser inspection with data (headless Chrome 158, 1400x1500 viewport)
Screenshots: `assets/screenshots/populated/`. Launched with `python -m streamlit run app/main.py`.

| Page and state | Observed |
|---|---|
| Season Dashboard | 24 races, 4 unique winners, 702 stationary stops of 821 records, fastest box stop 1.800 s (Oscar PIASTRI, Qatar GP), pit-lane transit 27.853 s shown separately; winners chart and table render |
| Race Explorer, Australia | Classification (Norris, Piastri, Verstappen top 3); Pit tab 82 records, 34 stationary, fastest 2.300 s; Weather 15.7 °C air, 18.9 °C track, 78.4 %, wet, 178 observations; Tyre tab shows the invalid-stint banner (5 excluded) and compound-coloured bars |
| Race Explorer, Monaco / China | Monaco 40 records, 39 stationary, 2.000 s, dry, 160 observations, 4 stints excluded; China 25 records, 24 stationary, 2.100 s, dry, 154 observations |
| `INTERMEDIATE` label (DEF-002) | **Visually confirmed on real data** (Australia): dark readable text on green bars. 5 + 4 excluded stints in Australia and Monaco |
| Driver Profile | #30 Liam LAWSON: 24 races, 5 DNF, avg 11.42, 2 teams with transfer notice (Red Bull Racing, Racing Bulls). #22 Yuki TSUNODA: 1 DNF, avg 12.30, 2 teams (Racing Bulls, Red Bull Racing) |
| Team Comparison | 10 teams, separate podium/top-10 and GP-points charts. Removing all teams shows "Select at least one team above to inspect comparisons." |
| Pit Wall | Default 821 / 702 / 1.800 s. Race=Monaco plus Team=McLaren gives 4 records, 4 stationary, 2.200 s. Tabs: Fastest, Longest Valid Stints, Pit Stops by Race, Strategy & Weather (sample sizes and a "not causal" note) |

**Not exercised in the browser:** the optional team/driver filters on Race Explorer, the "Refresh Cached Data" button (cache clearing is timed in 8.6), the other 21 races, keyboard navigation and small/mobile viewports.

### 8.5 UAT walkthrough (AGENT-RUN, NOT HUMAN SIGN-OFF)
These steps were performed by an AI assistant in the real browser. They do **not** count as human UAT.

| Scenario | Persona | Actual result | Agent status | Notes |
|---|---|---|---|---|
| UAT-01 | Enthusiast | Winners, Australia, Monaco and China values as in 8.4 | PASS | Matches the expected values in section 3 |
| UAT-02 | Analyst | #30 and #22 transfers shown; team podiums, top-10 and GP points shown separately; empty selection handled | PASS | |
| UAT-03 | Analyst | Filters narrow KPIs correctly; stationary box time (1.800 s) and pit-lane transit (27.853 s) shown separately; Q21/Q25/Q26 tables show sample sizes (for example wet 6 races/266 records, dry 18/555) | PASS | |
| UAT-04 | First-time user | All 5 pages reachable from the sidebar; units shown (s, L, °C, %); empty-database and database-down states are friendly and show no secrets (`qa-no-data/`) | PASS with observations | See DEF-006 to DEF-009 |

*(Historical status as of `2026-12-09`; superseded by project-owner human UAT completion and final release approval dated `2026-12-13` in Section 14.)*

### 8.6 Performance (reproduced)
Method: `AppTest` in one Python process; for each page, 5 cycles of (clear `st.cache_data` and `st.cache_resource`, 1 cold render, then 5 warm renders) = 5 cold and 25 warm runs per page. Filter and refresh: 5 runs each. `EXPLAIN ANALYZE` on Q01–Q26 (5 runs each, median). Single CPU, so figures are indicative.

| Page | Cold median (min–max) ms | Warm median (min–max) ms |
|---|---|---|
| Season Dashboard | 159.2 (141.4–557.1) | 110.8 (106.2–204.6) |
| Race Explorer | 266.1 (260.1–342.3) | 230.3 (214.9–326.9) |
| Driver Profile | 187.8 (158.7–261.7) | 147.5 (136.6–194.8) |
| Team Comparison | 275.1 (240.1–328.2) | 249.7 (223.5–371.9) |
| Pit Wall | 258.6 (241.6–347.4) | 186.8 (175.5–277.6) |

- Filter rerun (Race Explorer, switch to Round 8): median 171.5 ms (161.5–191.9).
- Cache clear plus re-render (Race Explorer): median 261.6 ms (244.7–357.2).
- SQL: all 26 queries well under the 500 ms test limit; fastest Q02 0.04 ms, slowest Q21 3.80 ms (worst single run 4.16 ms).
- These differ from the Windows figures in section 5 (for example Season Dashboard 31.9 ms there), which reflects different hardware and run counts. The Windows run did not record its run count. All results are far below the 3 s interactive target.

### 8.7 Observations (logged as Low defects)
- Driver headshots load from `media.formula1.com`; this sandbox cannot reach it, so a broken-image icon appeared. Verify on a networked machine (DEF-006).
- `requirements.txt` uses ranges, so a fresh install gets newer packages than the Windows run; all tests still pass (DEF-007).
- Pit Wall strategy tables show raw column names (`race_sample_size`, `avg_pit_records_per_race`) and need horizontal scrolling (DEF-008).
- One-lap stints in the tyre chart have unreadable labels (DEF-009).
- Team lines for Red Bull Racing and Racing Bulls on the driver chart are both blue; legend and markers help, but colour alone is similar.

---

## 9. Verification classification and exact native environment

### 9.1 Classification of every check
| Class | Meaning |
|---|---|
| **A. Native** | Verified in this QA run on Linux with native PostgreSQL 16 (not Docker) |
| **B. Reported** | Reported earlier from the Windows Docker setup; not reproduced by this run |
| **C. Pending: Devansh** | Docker Compose fresh-clone verification on Windows (`DOCKER_FRESH_CLONE_VERIFICATION.md`) |
| **D. Pending: humans** | Human UAT (`UAT_REVIEWER_PACK.md`) |
| **E. Blocked** | Hosted deployment: no account, managed database URL or secrets |

| Check | Class |
|---|---|
| Dataset extraction (125 files), raw record counts | A |
| Schema, load, idempotent re-run, 9 table counts, 5 views | A |
| `scripts/verify_2025_load.py` (16 checks) | A |
| Full regression: 67 collected, 67 passed | A |
| Browser inspection of all 5 populated pages, no-data and database-down states | A |
| Performance reproduction | A (single CPU, indicative) |
| Read-only database role; secrets-file configuration; entry-command behaviour | A |
| Compose file and disposable override: `docker compose config` only | A (no containers started) |
| Windows Docker results in `DEPLOYMENT_GUIDE.md` section 8; Windows pytest 57/57 and timings 30.6–1,252.5 ms | B |
| Container start-up and `--wait` health, volume persistence, restart, fresh clone on Docker | C |
| Human UAT-01 to UAT-04 sign-off | D |
| Hosted deployment | E (`NOT VERIFIED / BLOCKED`) |

### 9.2 Exact native environment and commands
**Machine:** Linux 6.18 x86_64, 1 CPU, 4 GB RAM, Ubuntu 24.04, Python 3.12.3, PostgreSQL 16.16 (Ubuntu package), Streamlit 1.68.0, Plotly 6.9.0, pandas 3.1.2, SQLAlchemy 2.1.10, psycopg 3.3.10, headless Chrome 158.

```bash
# PostgreSQL 16 instance (separate data directory; port 5434 for the fresh-clone run, 5433 for the working copy)
apt-get install -y postgresql
initdb -E UTF8 --locale=C.UTF-8 -D /tmp/pg/f
pg_ctl -D /tmp/pg/f -o '-p 5434 -k /tmp/pg' -l /tmp/pg/logf start
psql -h /tmp/pg -p 5434 -c "create user apexline_user password '***' superuser" -c "create database apexline owner apexline_user"

# Fresh clone and patch
git clone https://github.com/devansh54/apexline.git /tmp/fresh        # HEAD 0b4763a
cd /tmp/fresh && git apply /tmp/draft.patch                            # applied cleanly
python -m venv venv && pip install -r requirements.txt
sed 's#:5433#:5434#g; s/CHANGE_ME/***/g' .env.example > .env          # DB_NAME=apexline, DATABASE_URL port 5434

# Data, load, verify, test
mkdir -p data/raw && unzip apexline_raw_2025.zip -d data/raw           # 125 files
python -m src.database.pipeline                                        # run twice
python scripts/verify_2025_load.py
python -m pytest
python -m streamlit run app/main.py
```

### 9.3 Fresh-clone results (native, class A)
| Step | Result |
|---|---|
| Clone of `main` | `0b4763a`, clean tree, no `.env`, no `data/` folder (as expected) |
| `git apply` of the P5 patch | Applied cleanly |
| Extract archive | 125 files |
| `python -m src.database.pipeline` ×2 | Both completed (exit 0); counts unchanged |
| `python scripts/verify_2025_load.py` | 16 of 16 PASS, exit 0 |
| `python -m pytest --collect-only` | 67 tests collected |
| `python -m pytest` | **67 passed, 0 failed, 0 skipped** in 10.9 s |

**First attempt, explained:** the first fresh-clone run used a database named `apexline_fresh` and gave `64 passed, 3 errors`. The three errors were the intentional guard in `tests/integration/test_postgres_p2.py` that requires the database to be named `apexline`. It was not a defect; the run was repeated on a separate PostgreSQL instance with a database named `apexline`. The Docker procedure therefore keeps `DB_NAME=apexline` and isolates the stack with a different container, volume and port.

### 9.4 Hosting-configuration checks (native, class A)
| Check | Result |
|---|---|
| Role `apexline_ro` (NOSUPERUSER, `SELECT` on all tables) runs all 5 pages via `AppTest` | 0 exceptions, 0 errors on every page |
| `DELETE FROM pit_stops` as `apexline_ro` | `permission denied for table pit_stops` |
| `.env` absent; `DATABASE_URL` only in `.streamlit/secrets.toml` (git-ignored); `python -m streamlit run app/main.py` | App connected and rendered the dashboard |
| Plain `streamlit run app/main.py` | `ModuleNotFoundError: No module named 'app'` (**DEF-010**) |
| `PYTHONPATH=. streamlit run app/main.py` | Works |

### 9.5 Docker configuration (config only)
`docker compose config` (Compose CLI v2.29.7, no daemon): a missing `DB_PASSWORD` stops with "required variable DB_PASSWORD is missing a value"; with `DB_PASSWORD` and `DB_PORT=5543` the service is `postgres:16`, bound to `127.0.0.1:5543`, with the pg_isready healthcheck; adding the disposable override changes only the container name (`apexline-postgres-fresh`) and volume (`apexline_pgdata_fresh`). **No container was started.**

### 9.6 Not verified (and who verifies it)
| Item | Owner |
|---|---|
| Docker Compose start-up, health, persistence, restart, fresh clone | Devansh |
| Human UAT-01 to UAT-04 | Human reviewers, coordinated by Harsh |
| Hosted deployment | Blocked until infrastructure exists |
| Keyboard and small-screen checks; Race Explorer team/driver filters; "Refresh Cached Data" button in a browser | Optional, not done (desktop `DevToolsActivePort` unavailable on Windows host) |

---

## 10. Final Verification & Docker Fresh-Clone Audit (Windows 11, 2026-12-10)

Executed against merged `main` (`abb2849`) and branch `devansh-final-verification` on **Windows 11, Python 3.12.10, Docker Desktop (`postgres:16.16`), Streamlit `1.68.0`, Plotly `6.9.0`, Pandas `3.1.2`, SQLAlchemy `2.1.10`, `psycopg 3.3.10`, `pytest 9.2.0`** (installed in a clean venv via `python -m pip install -r requirements.txt -c constraints.txt`, `pip check` exit `0`).

### 10.1 Docker Fresh-Clone Verification (Class C)
- Verified `D:\Coorix\ApexLine-final-verification` against disposable `apexline-postgres-fresh` (`127.0.0.1:5543`, volume `apexline_pgdata_fresh`).
- Staged `125` raw files (`2,176,472` bytes), ran `python -m src.database.pipeline` twice (exit `0`), verified `scripts/verify_2025_load.py` (`16/16 PASS`, `702` stationary stops, `9` invalid stints, `5/5` views).
- Verified `/_stcore/health` (`200 ok`), container restart recovery, database outage friendly error handling (password redacted), volume persistence across `docker compose down` / `up -d --wait`, and clean teardown deleting only `apexline_pgdata_fresh` while leaving `apexline-postgres`, `apexline_pgdata`, `courtiq_postgres`, and `pharmasense-db` untouched (`DOCKER_FRESH_CLONE_VERIFICATION.md`).

### 10.2 Regression & Defect Verification
- Initial `main` (`abb2849`) run on port `5543` uncovered **DEF-012** (`test_sqlalchemy_url_handles_special_password_characters` failed `5543 != 5433` due to env bleed from integration `.env` load). Fixed in `tests/unit/test_transformation_and_validation.py`.
- Resolved **DEF-005** in `tests/regression/test_e2e_p5.py`: `_require_populated_season_for_perf()` enforces populated counts (`24` / `479` / `821`), clears caches before cold runs, logs environment/timings, and is verified by `test_def005_performance_guard_rejects_empty_and_unavailable_db`.
- Resolved **DEF-007** by adding verified Python 3.12 `constraints.txt`.
- Reproduced **DEF-010** (`ModuleNotFoundError: No module named 'app'` under plain `sys.path`), verified canonical `python -m streamlit run app/main.py` works cleanly.
- Checked **DEF-006** on networked Windows: `20/20` non-null `headshot_url` entries from `media.formula1.com` returned `HTTP 200` (`#43` Franco Colapinto has no URL).
- Confirmed **DEF-008** (raw snake_case columns in `pit_wall.py` Q21/Q25/Q26 & leaderboards) and **DEF-009** (`56` short stints `<= 2` laps in Australia GP) and routed minimal fix proposals to Nilakshi without altering `app/`.
- **Clean-venv full regression (`pytest -q` on `-c constraints.txt`):** **68 passed, 0 failed, 0 skipped** (`33.84s`).
- Live Chrome DevTools inspection (`DevToolsActivePort`) was unavailable on the Windows host, so Windows interactive browser screenshots/keyboard checks were not performed; automated `AppTest`, `14/14` contract checks, and live HTTP checks verified runtime behaviour.

### 10.3 Repeated Populated Performance & SQL Timings (Windows 11, Class C)
Method: Clean `-c constraints.txt` venv against `apexline-postgres` (`127.0.0.1:5433`), `5` cycles of (`cache_data.clear()` + `cache_resource.clear()` -> `1` cold `AppTest` render + `5` warm renders = `5` cold & `25` warm per page); `5` runs per SQL query (`EXPLAIN ANALYZE`, median & range).

| Page / Target | Cold Median (min–max) ms | Warm Median (min–max) ms |
|---|---:|---:|
| Season Dashboard | 279.3 (150.6–580.7) | 168.3 (103.9–268.9) |
| Race Explorer | 485.4 (408.9–508.4) | 352.4 (286.7–471.0) |
| Driver Profile | 273.8 (268.6–305.8) | 247.1 (193.0–385.3) |
| Team Comparison | 401.5 (213.1–445.3) | 355.3 (182.5–446.2) |
| Pit Wall Leaderboards | 409.0 (362.7–424.5) | 302.8 (247.0–382.5) |

- **Race Explorer Filter Rerun (Monaco, 5 runs):** median `236.0 ms` (`196.3–332.3 ms`)
- **Race Explorer Cache Refresh (5 runs):** median `392.7 ms` (`324.0–420.3 ms`)
- **All 26 SQL Queries (`Q01`–`Q26`, 5 runs each):** median `0.034 ms` (`Q02`) to `2.655 ms` (`Q21`), worst single run `2.799 ms`.
- **All 14 UI Contracts (`src/analytics/contracts.py`):** executed directly against `apexline`, all `14/14` returned expected non-empty row/column schemas.
- **Historical Note (`2026-12-10`):** As of `2026-12-10`, human UAT (`UAT-01`–`UAT-04`) remained pending; superseded by project-owner closeout completion dated `2026-12-13` (Section 14).

---

## 11. Final Defect Resolution, Security Audit & Repeated Regression (2026-12-10)

Authorized final pass resolved the remaining open items (`DEF-006`, `DEF-008`, `DEF-009`, `DEF-010`), declared direct `Pillow>=11.0,<14.0` in `requirements.txt`, and expanded regression test coverage to **77 tests**:
- **`DEF-006` (`app/components/ui_helpers.py`, `app/pages/driver_profile.py`):** Hardened `load_driver_headshot_bytes()` with strict `https://media.formula1.com` allowlist, embedded credential/non-443 port/raw-IP rejection, `socket.getaddrinfo()` public-IP precheck (with residual DNS-rebinding TOCTOU window explicitly documented in `FINAL_ACCEPTANCE_REPORT.md` Section 3.3 rather than claiming absolute SSRF immunity), `_RestrictedRedirectHandler` (`<= 3` hops within allowlisted domain & public IPs), bounded `512 KiB` streaming reader (`16 KiB` chunks), `2048×2048` & `DecompressionBombWarning` guards, `@st.cache_data(ttl=3600, max_entries=64)` caching, and `build_driver_avatar_svg()` badge fallback. Verified across 17 deterministic security unit tests + all `20/20` real headshots `HTTP 200`.
- **`DEF-008` (`app/components/ui_helpers.py`, `app/pages/pit_wall.py`):** Replaced snake_case SQL column headers across all Pit Wall tables and stacked `Q21`/`Q25`/`Q26` full-width to eliminate desktop horizontal truncation while omitting `band_order` and preserving values and observational caveats.
- **`DEF-009` (`app/components/charts.py`):** Bar text labels on valid tyre stints now render only when `stint_laps >= 3` while keeping full lap details in `hovertemplate`.
- **`DEF-010` (`app/main.py`):** Added idempotent `_PROJECT_ROOT` (`Path(__file__).resolve().parents[1]`) resolution before `from app...`. Both `streamlit run app/main.py` and `python -m streamlit run app/main.py` returned HTTP `200 ok` on `/_stcore/health`, and live Playwright Chrome loaded the app directly from plain `streamlit run app/main.py`.
- **Static & Security Scans:** `compileall` (`exit 0`); targeted `ruff` across all modified/regression files (`All checks passed!`); `bandit -r app src scripts -ll` (`0` High, `0` UI URL warnings, `2` low-confidence fixed-table SQL-loop notices in `loader.py` & `verify_2025_load.py`); `pip-audit -r constraints.txt` on Python 3.12 (`No known vulnerabilities found`).
- **Full Regression (`pytest` executed twice sequentially):** **`77 collected, 77 passed, 0 failed, 0 skipped`** (`26.34s` and `25.80s`).
- **Live Browser Verification (Playwright + Headless Google Chrome on Windows 11, `assets/screenshots/final-qa/`):** Verified all 5 populated pages on Desktop (`1440×900`), Tablet (`768×1024`), and Mobile (`390×844`) with `horizontalOverflow: False`, keyboard `Tab` focus movement, live `#30` Lawson PNG headshot & `#43` Colapinto SVG badge (`0` broken images), `0` `1L`/`2L` bar labels on Australia Tyre Strategy SVG, clean Pit Wall Q21–Q26 tables with zero snake_case leaks, Team Comparison empty prompt, `Refresh Cached Data`, and DB outage friendly error (`0` secret leaks). *(Note: on `768×1024` tablet width with sidebar expanded, KPI labels show minor ellipsis while page `scrollWidth` stays `768px`; screen-reader AT audit was not performed.)*
- **Post-Fix Repeated Windows `AppTest` Performance (`5` cold + `25` warm runs per page):** Season Dashboard (`105.9` cold / `32.6 ms` warm), Race Explorer (`307.8` / `213.6 ms`), Driver Profile (`179.7` / `96.0 ms`), Team Comparison (`276.7` / `222.3 ms`), Pit Wall (`314.1` / `158.9 ms`), Monaco Filter Rerun (`230.7 ms`), Cache Refresh (`252.8 ms`).
- **Clean Final Commit Docker Acceptance (`apexline-postgres-final-qa` on `127.0.0.1:5543`):** recorded in `docs/qa/FINAL_ACCEPTANCE_REPORT.md` and `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md`.

---

## 12. Historical Pre-Merge UI Redesign & Release-Closure Verification (2026-12-11, `d013027`)

- **UI Redesign (`d013027`):** Implemented `.streamlit/config.toml`, `app/components/theme.py`, `assets/apexline_mark.svg`, `style_apexline_chart()` in `app/components/charts.py`, redesigned navigation shell & all 5 pages, and added `test_redesign_plotly_theme_and_html_escaping` (`0` modifications to `src/`, `sql/`, `requirements.txt`, or `constraints.txt`).
- **Automated Regression & Security (Disposable Docker PG16 `127.0.0.1:5543`):** `compileall` (`exit 0`), targeted `ruff` (`All checks passed!`), `pip check` (`No broken requirements found.`), Python 3.12 `pip-audit -r constraints.txt` (`No known vulnerabilities found`), `bandit -r app src scripts -ll` (`0` High across `5,050` LOC; `2` low-confidence fixed-table SQL notices in `loader.py` & `verify_2025_load.py`), `python -m src.database.pipeline` (`exit 0`), `scripts/verify_2025_load.py` (`16/16 PASS`), and `python -m pytest -q` (**`78 collected, 78 passed, 0 failed, 0 skipped`** in `52.19s`). Real `apexline-postgres`/`apexline_pgdata` untouched; `0` tests executed against Neon.
- **Browser & `axe-core` Accessibility QA (Read-Only `apexline_ro` on Disposable `5543`):** Captured `18` Playwright Chrome screenshots (`assets/screenshots/redesign-qa/`) across `1440×900`, `768×1024`, and `390×844` (`0` horizontal overflow, `0` broken images, `0` raw HTML blocks, `#43` SVG fallback, Team empty state, `Refresh Cached Data`, and DB outage error panel). `axe-core` WCAG 2.0/2.1 A/AA + Tab focus audit found `0` contrast, alt-text, form-label, button-name, or heading-order violations in ApexLine code (`3` upstream Streamlit `1.68.0` sidebar nav notices noted; screen-reader AT audit not performed).
- **Historical Pre-Merge Render & Neon Live Verification Status (`2026-12-11`, prior to PR #5 merge):** Public Render service `https://apexline-zjlr.onrender.com` was verified live (`HTTP 200 ok` on `/_stcore/health` via `curl.exe`), and headless Chrome Playwright verified all 5 pages on historical build `d013027`, `#30` Lawson headshot / `#22` Tsunoda transfer / `#43` Colapinto SVG fallback, Team Comparison dynamic colours & empty state, Pit Wall Monaco + McLaren filters, and tablet/mobile `0` overflow (`assets/screenshots/final-release-qa/`). *(An earlier probe had tested the misspelled `apexline-zj1r.onrender.com` URL and hit `404 no-server`.)* See Section 13 for the `2026-12-13` Neon privilege audit and post-merge `main` live verification.

---

## 13. Neon Privilege Audit & AI-Assisted Simulated UAT Closure (2026-12-13)

- **Neon PostgreSQL 18.7 Privilege Audit (`2026-12-13`):** On `2026-12-13`, the project owner completed a direct Neon SQL privilege audit of production role `apexline_app` on project `ApexLine`, branch `production`, database `Apexline` (`PostgreSQL 18.7`):
  - **Role attributes & memberships:** `rolcanlogin` permitted; `rolsuper`, `rolcreatedb`, `rolcreaterole`, `rolbypassrls`, `neon_superuser`, and `pg_write_all_data` disabled/false.
  - **Table & view privileges (`has_table_privilege()`):** `SELECT` permitted; `INSERT`, `UPDATE`, `DELETE`, and `TRUNCATE` denied.
  - **Database & schema privileges:** `CONNECT` on `Apexline` and `USAGE` on `public` permitted; database `CREATE` and schema `CREATE` denied.
  - **Evidence qualification:** The SQL Editor session executing the inspection was authenticated as `neondb_owner`; the privilege-checking functions explicitly evaluated `apexline_app`, and a separate authenticated SQL login as `apexline_app` was not established by this audit.
- **AI-Assisted Simulated UAT (`docs/qa/SIMULATED_UAT_REPORT.md` & `docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`):** Executed `28/28` steps pre-merge against PR #5 (`assets/screenshots/simulated-uat/`, `15` PNGs) and re-verified `28/28` steps plus viewport checks (`1440×900` all 5 pages; `768×1024` Season Dashboard; `390×844` Season Dashboard, Driver Profile & Pit Wall) post-merge on live `main` (`https://apexline-zjlr.onrender.com`, `0 px` overflow, `0` console errors, updated `"served from PostgreSQL"` footer confirming merged `9d0040e` → `bda5c8c` changes, `assets/screenshots/post-merge-uat/`, `19` PNGs), with isolated disposable Docker PG16 (`apexline-postgres-final-qa`, port `5543`) database outage & recovery (`UAT-04.5`–`UAT-04.6`, cleanly torn down afterward). *(Historical note: prior to the final closeout below, human UAT and Gate `G5` remained pending.)*

---

## 14. Final Project-Owner Human UAT & Gate G5 Closeout Addendum (`2026-12-13`)

- **Project-Owner Human UAT Completed (`2026-12-13`):** Project owner **Devansh Sharma** personally completed human UAT across all four scenarios (`UAT-01` `9/9`, `UAT-02` `6/6`, `UAT-03` `6/6`, `UAT-04` `7/7` — **`28/28 PASS`**) on ApexLine with zero issues or acceptance-blocking findings reported (`2026-12-13` attestation date; separate per-scenario timestamps, browser/device string, and human screenshots were not captured).
- **Gate G5 Approved & Phase P5 Completed:** Based on complete engineering verification, Neon least-privilege audit (`2026-12-13`), post-merge Render verification, AI-assisted simulated UAT (`28/28`), and project-owner human UAT (`28/28`), **Devansh Sharma formally approved Gate `G5` on `2026-12-13`**.
- **Final Release Status:** Phase **`P5`** is **COMPLETED**, PR #5 (`bda5c8c`) and PR #6 (`fbaf631`) are merged into `main`, and final ApexLine release & project closure are **APPROVED** (recorded in [`docs/team_execution/PROJECT_PHASE_TRACKER.md`](../team_execution/PROJECT_PHASE_TRACKER.md) via PR #7).
