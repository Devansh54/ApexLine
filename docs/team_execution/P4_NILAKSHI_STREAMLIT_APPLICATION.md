# ApexLine — Phase P4 Execution Specification: Streamlit Application (Nilakshi)

**Phase:** `P4` — Streamlit Application & Interactive Visualization  
**Owner:** **Nilakshi**  
**Handover Gate:** `G4` (Approver: **Devansh**)  
**Prerequisite Status:** `P0`, `P1`, `P2`, and `P3` are **COMPLETED** (`G2` and `G3` **APPROVED**).  
**Governance Reference:** Read `docs/team_execution/PROJECT_PHASE_TRACKER.md` first before making any changes.

---

## 7.1 Project Context & Completed Foundation (P0–P3)

**ApexLine** is an end-to-end Formula 1 analytics platform for the **2025 Formula 1 season**, transforming historical OpenF1 race data into interactive insights on race classifications, driver and team performance, pit-stop efficiency, tyre strategies, and weather conditions.

### Architecture & Verified Completed Layers
1. **P1 — OpenF1 API Extraction (`src/ingestion/`, Devansh — Completed):**
   - Captured all `25` 2025 meetings (`24` GP meetings + `1` Pre-Season Testing), `123` sessions, and `120/120` race-session API endpoints (`drivers`, `session_result`, `pit`, `stints`, `weather`) into local raw snapshots (`data/raw/year=2025/`).
2. **P2 — Transformation, Validation & PostgreSQL 16 (`src/transformation/`, `src/validation/`, `src/database/`, `sql/schema.sql`, Devansh — Completed):**
   - Loaded curated, referentially intact 2025 tables into PostgreSQL 16 (`apexline-postgres` via `docker-compose.yml`, host `127.0.0.1:5433`):
     - `meetings` (`25`), `sessions` (`123`), `drivers` (`21`), `teams` (`10`), `session_driver_entries` (`479`), `race_results` (`479` GP rows, `0` Sprint rows), `pit_stops` (`821`), `tyre_stints` (`1,318`), `race_weather_summary` (`24`), `ingestion_runs`.
3. **P3 — SQL Analytics & Data Contracts (`sql/views.sql`, `sql/queries.sql`, `src/analytics/`, Mansi — Completed & G3 Approved):**
   - **5 PostgreSQL Views (`sql/views.sql`):** `v_gp_race_sessions`, `v_race_results_analytics`, `v_pit_stops_analytics`, `v_tyre_stints_analytics`, `v_race_weather_analytics`.
   - **26 Verified SQL Queries (`sql/queries.sql`):** `Q01`–`Q26` executable via `src/analytics/query_runner.py` (`run_query(query_number, params=None, engine=None)`).
   - **14 Parameterized Python Data Contracts (`src/analytics/contracts.py`):**
     - **Season Dashboard:** `get_season_summary(year=2025, engine=...)`, `get_season_winners(year=2025, engine=...)`
     - **Race Explorer:** `get_race_selector(year=2025, engine=...)`, `get_race_classification(session_key, engine=...)`, `get_race_pit_stops(session_key, engine=...)`, `get_race_weather(session_key, engine=...)`, `get_race_tyre_stints(session_key, engine=...)`
     - **Driver Profile:** `get_driver_selector(engine=...)`, `get_driver_kpis(driver_number, year=2025, engine=...)`, `get_driver_race_history(driver_number, year=2025, engine=...)`
     - **Team Comparison:** `get_team_comparison(year=2025, engine=...)`
     - **Pit Wall Leaderboards:** `get_fastest_stationary_stops(limit=10, session_key=None, driver_number=None, team_name=None, engine=...)`, `get_longest_valid_stints(limit=10, session_key=None, driver_number=None, team_name=None, compound=None, engine=...)`, `get_pit_stops_per_race(limit=24, session_key=None, driver_number=None, team_name=None, engine=...)`
   - Full column contracts, NULL policies, and assumptions are documented in `docs/query_catalogue.md` and `docs/data_dictionary.md`.

### How Streamlit Must Consume Analytics
- **Database-only at runtime:** Never import or call `src/ingestion/` or the OpenF1 REST API from Streamlit.
- **Consume P3 contracts & queries:** Call `src/analytics/contracts.py` and `src/analytics/query_runner.py` (`Q01`–`Q26` where needed, e.g., `Q21` strategy comparison or `Q23`–`Q26` weather insights) through a thin `app/data_access/` layer rather than duplicating SQL logic inside page modules.
- **Reuse Engine & Cache Queries:** Use `Settings.from_env()` + `create_db_engine(settings)` wrapped in `@st.cache_resource` (shared PostgreSQL connection pool) and pass `engine=...` into `contracts.py` / `query_runner.py` functions wrapped in `@st.cache_data`.
- **Important Note:** Do **not** modify `sql/schema.sql`, `sql/views.sql`, `sql/queries.sql`, `src/ingestion/*`, `src/transformation/*`, `src/validation/*`, `src/database/*`, or `src/analytics/*` unless an upstream defect is escalated and approved by Devansh. (Also ignore any unmerged experimental `dashboard/` files from earlier branches; Nilakshi's authoritative UI location is `app/` per `System Architecture and Implementation Plan.docx` Section 2.2.)

---

## 7.2 Nilakshi's Exclusive Responsibilities — P4 (5 Streamlit Modules)

Build the interactive Streamlit + Plotly application under `app/` covering all **five** approved modules from `F1 Pit Wall Analytics - Final DA Project.pdf`, `Business Analysis and Requirements.docx`, and `System Architecture and Implementation Plan.docx`:

### 1. Season Dashboard (`Homepage`)
- **KPI Cards:** Total 2025 Grand Prix races (`24`), unique race winners (`4`), total stationary pit stops vs total pit-lane records, and fastest stationary pit stop (`seconds`, holder name, team, and Grand Prix — explicitly labeled as stationary stop time).
- **Race Winners Table:** Calendar-ordered (`round_number`, `meeting_name`, `country_name`, `race_start`, `driver_name`, `team_name` with colour swatch/badge, `number_of_laps`, `points`).
- **Season Context Extras (Optional):** Quick navigation jump or summary chart of wins/podiums and observational weather summary (`Q25`/`Q26` with clear observational disclaimer).

### 2. Race Explorer
- **Grand Prix Selector:** Dropdown ordered chronologically via `get_race_selector()` (showing Round + Grand Prix + Country).
- **Optional In-Race Filter:** Driver and/or team filter updating the classification, pit stops, and stint chart consistently.
- **Weather Summary Panel:** `avg_air_temp` (°C), `avg_track_temp` (°C), `max_track_temp` (°C), `avg_humidity` (%), `had_rain` (`Wet` / `Dry` occurrence badge — never rainfall volume), and `observation_count`.
- **Full Classification Table:** `position` (handling `NULL` unclassified clearly as `DNF` / `DNS` / `DSQ`), `driver_name`, `team_name`, `number_of_laps`, `gap_to_leader_raw`, `points`, status flags.
- **Pit Stop Table:** Distinguishes stationary `stop_duration_seconds` (showing `—` / `N/A` when `NULL`, e.g., Safety Car drive-throughs) from `lane_duration_seconds` (`seconds`).
- **Tyre Strategy Chart (Plotly Horizontal Bar / Gantt):** One horizontal row per driver, split into stints (`lap_start` to `lap_end`), coloured consistently by compound:
  - `SOFT`: Red (`#E80020` / `#FF3333`)
  - `MEDIUM`: Yellow (`#FFD700` / `#F5C518`)
  - `HARD`: White / Light Grey (`#E5E7EB` with dark border/text)
  - `INTERMEDIATE`: Green (`#39B54A`)
  - `WET`: Blue (`#0072CE`)
  - Unknown/missing compound: Neutral slate (`#6B7280`)
  - Handle invalid lap-range stints (`is_valid_lap_range = FALSE`) gracefully (exclude from bar width or annotate clearly without rendering negative-width bars!).

### 3. Driver Profiles
- **Driver Search / Select:** Dropdown/search via `get_driver_selector()`.
- **KPI Summary:** Wins, podiums, DNFs (with DNS/DSQ shown separately if non-zero), average classified position (with `classified_races / races_entered` sample count), and teams raced for (`teams_raced_for`).
- **Mid-Season Team Change Visibility:** Clearly display per-race `team_name` / `team_colour` for drivers who switched teams (`#22` Yuki Tsunoda, `#30` Liam Lawson).
- **Race-by-Race Finishing Position Chart (Plotly):** Chronological trend across rounds (`y`-axis inverted so `P1` is at the top!), distinguishing unclassified (`DNF`/`DNS`/`DSQ`) markers rather than plotting `0`.

### 4. Team Comparison
- **Team Multi-Select Filter:** Compare 2+ or all 10 constructors via `get_team_comparison()`.
- **Core Metrics & Visuals:** Podiums, **Top-10 Finishes** (explicitly labeled distinct from `total_gp_points`), DNFs, and average stationary pit-stop duration (`avg_stop_duration_seconds`) alongside `measured_stop_count` and `avg_lane_duration_seconds`.
- **Team Colours:** Use each team's `team_colour` (`#` + 6-char hex) in Plotly charts **as a supplementary visual cue** alongside explicit team names, legends, and readable contrast.

### 5. Pit Wall Leaderboards
- **Three Leaderboard Views / Tabs:**
  1. **Fastest Stationary Pit Stops:** Ranked by `stop_duration_seconds` (also displaying `lane_duration_seconds` separately).
  2. **Longest Valid Tyre Stints:** Ranked by `stint_laps` (`is_valid_lap_range = TRUE`).
  3. **Most Pit Stops in a Race:** Ranked by `total_pit_records` and `measured_stationary_stops`.
- **Interactive Filters:** Race (`session_key`), Team (`team_name`), Driver (`driver_number`), Tyre Compound (`compound`), and Top-N (`limit` slider/selector).
- **Strategy & Weather Context (Optional Tab):** Surface `Q21` (1-stop vs 2-stop vs 3+-stop average classified position) and `Q25`/`Q26` (wet vs dry & temperature bands) with sample counts and explicit non-causal observational notes.

---

## 7.3 Technical Implementation Requirements

### Required Directory Structure (`app/`)
Follow `System Architecture and Implementation Plan.docx` Section 2.2:
```text
app/
├── __init__.py
├── app.py                   # Streamlit entry point, global page config, navigation, methodology footer
├── data_access/
│   ├── __init__.py
│   └── repository.py        # Cached DB engine (@st.cache_resource), @st.cache_data wrappers around src/analytics
├── components/
│   ├── __init__.py
│   ├── charts.py            # Reusable Plotly chart builders (tyre stints, driver trend, team comparison)
│   └── ui_helpers.py        # KPI cards, formatted tables, empty/error states, team/compound colour helpers
└── pages/
    ├── __init__.py
    ├── 1_Season_Dashboard.py
    ├── 2_Race_Explorer.py
    ├── 3_Driver_Profile.py
    ├── 4_Team_Comparison.py
    └── 5_Pit_Wall_Leaderboards.py
```
*(You may use `st.navigation` with `st.Page` in `app/app.py` or Streamlit's multipage `pages/` convention—choose one clean navigation pattern consistently and test every route.)*

### Engineering & Security Controls
- **Configuration:** Read `.env` via `Settings.from_env()`; never hardcode DB passwords, hostnames, or tokens.
- **Caching & Performance:** Use `@st.cache_resource` for the SQLAlchemy `Engine` and `@st.cache_data(ttl=...)` for read queries; keep common page interactions fast (`<= 3s` provisional target).
- **Error Handling & Empty States:** Catch `SQLAlchemyError` / connection errors cleanly in `app/data_access/` and display a clear, actionable UI error message (never leak raw DB credentials/DSNs in `st.error`!). Render helpful empty-state notices when filters yield 0 rows instead of crashing or showing misleading zeros.
- **No Live API Calls:** Verify zero `requests` / `src.ingestion` imports inside `app/`.
- **Dependencies:** Only use packages already in `requirements.txt` (`streamlit`, `plotly`, `pandas`, `SQLAlchemy`, `psycopg`), or justify and pin any required addition.

---

## 7.4 Design & Usability Standards

Design ApexLine to feel like a clean, modern motorsport pit-wall analytics tool:
- **Visual Hierarchy:** Crisp header + subtitle per page, top-level KPI row, interactive filter bar (sidebar or top container), primary analytical charts, and inspectable data tables.
- **Units & Clarity:** Label every duration in `seconds`, temperatures in `°C`, humidity in `%`, and stint lengths in `laps`. Keep stationary `stop_duration_seconds` visually distinct from pit-lane `lane_duration_seconds`.
- **Accessibility & Contrast:** Never rely solely on team colours without labels/legends; ensure readable contrast on light/dark chart elements (especially `HARD` compound white/grey bars).
- **Methodology & Source Footnote:** State clearly in the app that data covers the completed **2025 Formula 1 season** from the unofficial **OpenF1 API** stored in PostgreSQL, and that strategy/weather comparisons are observational.

---

## 7.5 Testing Requirements for P4

Write automated tests under `tests/unit/` and `tests/integration/` (do **not** weaken existing P0–P3 tests):
1. **Unit Tests (`tests/unit/test_app_components.py`):**
   - Pure UI/chart helper tests (tyre compound color mapping, invalid lap-range filtering before chart rendering, null formatting for DNF/drive-throughs, team color hex normalization).
   - Verify no OpenF1 / `src.ingestion` imports exist in `app/`.
2. **Data-Access & Page Integration Tests (`tests/integration/test_streamlit_p4.py`):**
   - Verify `app/data_access/` retrieves expected data from PostgreSQL 16 via `src/analytics/contracts.py`.
   - Use `streamlit.testing.v1.AppTest` (included with `streamlit 1.56.0`) to execute `app/app.py` and all 5 pages headlessly against PostgreSQL, testing:
     - Initial render with zero uncaught exceptions (`assert not at.exception`).
     - Interactive filter changes (selecting a Grand Prix, selecting driver `#30` with team switch, multi-selecting teams, filtering leaderboards by compound/team).
     - Empty-filter state handling and simulated DB connection-error handling (graceful error banner, no leaked DSN/password).
3. **Full Regression Suite:** Run `pytest` across all P0, P1, P2, P3, and P4 unit + integration tests and confirm 100% pass rate.

---

## 7.6 Strict P4 Completion Criteria & Stop Rule

Phase P4 is complete **only** when:
- All 5 Streamlit pages (`Season Dashboard`, `Race Explorer`, `Driver Profile`, `Team Comparison`, `Pit Wall Leaderboards`) are implemented cleanly under `app/`.
- All data reads go exclusively through PostgreSQL + `src/analytics/` (zero OpenF1 calls, zero duplicated SQL business logic).
- All P4 unit/UI tests and full P0–P3 regression tests pass (`pytest`).
- `docs/team_execution/PROJECT_PHASE_TRACKER.md` is updated (`P4` set to `READY FOR REVIEW`) and a concise P4 handover report + run instructions are prepared.
- No critical or high-severity defects remain.

### Mandatory AI Stop Instruction

At the end of Phase P4, the AI agent **MUST**:
1. Run all P4 and P0–P3 regression tests and record exact outputs.
2. Update `docs/team_execution/PROJECT_PHASE_TRACKER.md`, marking `P4` as `READY FOR REVIEW`.
3. Produce the P4 handover report listing all files created/modified and any known limitations.
4. Announce clearly:
   > `YOUR ASSIGNED PHASE IS COMPLETE – READY FOR REVIEW.`
5. State explicitly:
   > `STOP: Do not begin the next person's phase. Await approval from Devansh.`

**Do NOT begin Harsh's P5 deployment and final integration responsibilities. Gate G4 requires formal approval from Devansh.**
