# ApexLine — Phase P3 Execution Specification: SQL Analytics Layer (Mansi)

**Phase:** `P3` — SQL Analytics & Metric Contracts  
**Owner:** **Mansi**  
**Handover Gate:** `G3` (Approver: **Devansh**)  
**Prerequisite Status:** `P0`, `P1`, and `P2` are **COMPLETED** and `G2` is **APPROVED**.  
**Governance Reference:** Read `docs/team_execution/PROJECT_PHASE_TRACKER.md` first before making any changes.

---

## A. Project Context & Architecture

**ApexLine** is an end-to-end Formula 1 Data Analytics Platform for the **2025 Formula 1 season**, built with:
- **Python 3.12** (`requests`, `pandas`, `SQLAlchemy`, `psycopg`, `pytest`)
- **OpenF1 REST API** (`https://api.openf1.org/v1`) for historical 2025 race data
- **PostgreSQL 16** (Dockerized local relational database)
- **SQL** for reusable analytical views, metric definitions, and parameterized queries
- **Streamlit + Plotly** (Phase P4, downstream) for interactive visualization

### End-to-End Architecture Flow
1. **API Ingestion (`P1`, Devansh — Done):** Fetches 2025 meetings, sessions, drivers, session results, pit stops, tyre stints, and weather from OpenF1 and stores raw JSON snapshots locally under `data/raw/year=2025/`.
2. **Transformation & Validation (`P2`, Devansh — Done):** Cleans, normalizes UTC timestamps and booleans, preserves `NULL` semantics, resolves session-scoped driver-team affiliations, and validates referential integrity.
3. **PostgreSQL Storage (`P2`, Devansh — Done):** Loads curated relational tables into PostgreSQL 16 (`sql/schema.sql`).
4. **SQL Analytics Layer (`P3`, Mansi — THIS PHASE):** Implements and validates all analytical SQL queries (`Q-01`–`Q-26`), reusable database views (`sql/views.sql`), parameterized query catalogue (`sql/queries.sql`), and a typed Python query-access/contract layer (`src/analytics/`) tested directly against PostgreSQL 16.
5. **Streamlit Application (`P4`, Nilakshi — BLOCKED until G3):** Will consume Mansi's approved SQL views/contracts without calling OpenF1 or duplicating SQL logic across UI pages.
6. **Integration, UAT & Deployment (`P5`, Harsh — BLOCKED until G4):** Will execute full-system integration, regression, UAT, and deployment verification.

---

## B. Existing Completed Work (P0, P1, P2)

Do **not** recreate, overwrite, or refactor these completed modules:

### 1. Repository Files Already Implemented
- **Configuration & Infrastructure:**
  - `docker-compose.yml`: Defines PostgreSQL 16 container `apexline-postgres` (`postgres:16`), localhost binding `127.0.0.1:5433->5432`, persistent volume `apexline_pgdata`, and healthcheck.
  - `.env.example`: Environment variable template (placeholders only).
  - `src/config.py`: `Settings.from_env()` and `Settings.sqlalchemy_database_url()` (uses `DATABASE_URL` or `DB_HOST`/`DB_PORT`/`DB_NAME`/`DB_USER`/`DB_PASSWORD` via `sqlalchemy.engine.URL.create` for safe special-character handling).
  - `requirements.txt`, `pytest.ini`, `.gitignore`.
- **P1 Ingestion (`src/ingestion/`):**
  - `client.py` (`OpenF1Client` with rate-limit pacing, retries, JSON shape validation), `discovery.py` (session manifest classifying GP `Race` vs `Sprint`, `Practice`, `Qualifying`, `Testing`, cancelled), `storage.py` (`RawSnapshotStore`), `extractor.py` (CLI extractor; `120/120` 2025 race endpoints captured).
- **P2 Transformation, Validation & Database (`src/transformation/`, `src/validation/`, `src/database/`, `sql/`):**
  - `src/transformation/normalizers.py`, `src/transformation/pipeline.py`
  - `src/validation/checks.py`
  - `sql/schema.sql` (authoritative PostgreSQL 16 DDL)
  - `src/database/connection.py` (`create_db_engine`, `check_connection`, `apply_schema`)
  - `src/database/loader.py` (transactional, idempotent `ON CONFLICT` loader)
  - `src/database/pipeline.py` (CLI loader: `python -m src.database.pipeline`)
- **Documentation & Existing Tests:**
  - `docs/reconciliation_and_baseline.md`, `docs/task_dependency_map.md`, `docs/data_dictionary.md`
  - `tests/fixtures/openf1_samples.py`
  - `tests/unit/test_config.py`, `test_openf1_client.py`, `test_discovery.py`, `test_storage_and_extractor.py`, `test_transformation_and_validation.py` (**22 unit tests passing**)
  - `tests/integration/test_postgres_p2.py` (**3 PostgreSQL integration tests passing**)

### 2. PostgreSQL Schema & Verified 2025 Row Counts
Inspect `sql/schema.sql` and `docs/data_dictionary.md` before writing SQL. Key tables and loaded 2025 counts:

| Table | Primary Key | Foreign Keys | Verified Rows | Critical Domain Semantics |
| :--- | :--- | :--- | ---: | :--- |
| `meetings` | `meeting_key` | — | 25 | Includes `1` Pre-Season Testing (`is_testing = TRUE`) and `24` GP meetings (`is_testing = FALSE`). `circuit_type` values: `'Permanent'`, `'Temporary - Street'`, `'Temporary - Road'`. |
| `sessions` | `session_key` | `meeting_key -> meetings` | 123 | Includes Practice, Qualifying, Sprint (`session_name = 'Sprint'`, `session_type = 'Race'`), and Grand Prix Race (`session_name = 'Race'`, `session_type = 'Race'`). **Always filter `session_name = 'Race' AND session_type = 'Race' AND NOT is_cancelled` for GP races.** |
| `drivers` | `driver_number` | — | 21 | Season-scoped driver attributes (`full_name`, `first_name`, `last_name`, `name_acronym`, `broadcast_name`, `headshot_url`). |
| `teams` | `team_id` | — | 10 | `team_name` (`UNIQUE`), `default_colour` (`CHAR(6)` hex without `#`). |
| `session_driver_entries` | `(session_key, driver_number)` | `session_key -> sessions`, `driver_number -> drivers`, `team_id -> teams` | 479 | **Authoritative team mapping per race.** Car `#22` and `#30` raced for both `Racing Bulls` and `Red Bull Racing` in 2025. |
| `race_results` | `(session_key, driver_number)` | `(session_key, driver_number) -> session_driver_entries` | 479 | GP Race sessions only (0 Sprint rows). Columns: `position` (`NULL` if unclassified), `number_of_laps`, `points` (`NUMERIC(5,1) NULL`), `duration_seconds`, `gap_to_leader_raw` (e.g., `'+1 LAP'`), `gap_to_leader_seconds`, `dnf`, `dns`, `dsq`. |
| `pit_stops` | `pit_stop_id` | `(session_key, driver_number) -> session_driver_entries` | 821 | Unique natural key `(session_key, driver_number, lap_number, date_utc)`. `lane_duration_seconds` = pit-lane transit; `stop_duration_seconds` = stationary box time (**NULL for SC pit-lane drive-throughs**). |
| `tyre_stints` | `(session_key, driver_number, stint_number)` | `(session_key, driver_number) -> session_driver_entries` | 1,318 | `compound`, `lap_start`, `lap_end`, `tyre_age_at_start`, `is_valid_lap_range`. **9 source rows have `lap_end < lap_start` (`is_valid_lap_range = FALSE`)** — exclude or handle explicitly in length calculations. |
| `race_weather_summary` | `session_key` | `session_key -> sessions` | 24 | One summary per GP race (`avg_air_temp`, `avg_track_temp`, `max_track_temp`, `avg_humidity`, `had_rain` boolean occurrence flag, `observation_count`, `first_observation_utc`, `last_observation_utc`). |
| `ingestion_runs` | `run_id` | — | Audit | Operational batch load metadata (`batch_id`, `stage`, `entity_name`, `status`, `row_count`). |

### 3. Database Connection Setup (No Secrets in Repo)
1. Ensure Docker Desktop is running and start the isolated database: `docker compose up -d --wait`.
2. Create your local `.env` from `.env.example` (never commit `.env` or real passwords):
   - Host: `127.0.0.1`, Port: `5433`, Database: `apexline`, User: `apexline_user`, Password: `<your local password matching the container>`.
3. If the database volume is empty on a fresh machine, run `python -m src.ingestion.extractor` (if raw snapshots aren't present locally) followed by `python -m src.database.pipeline`.
4. Connect in Python using existing `Settings.from_env()` and `create_db_engine(settings)` from `src/database/connection.py`.

---

## C. Mansi's Exact Responsibilities — P3 SQL Analytics (`Q-01` to `Q-26` + UI Contracts)

Mansi owns the complete SQL analytics layer. Implement **all 26 analytical requirements** derived from `F1 Pit Wall Analytics - Final DA Project.pdf`, `Business Analysis and Requirements.docx`, and `System Architecture and Implementation Plan.docx`, plus stable contract views/functions ready for Nilakshi's 5 Streamlit pages.

### Global Analytical Validity Rules (Mandatory Across All Queries)
- **Grand Prix Scope:** Unless explicitly querying all weekend sessions (`Q-03`, `Q-04`), filter `s.session_name = 'Race' AND s.session_type = 'Race' AND s.is_cancelled = FALSE AND m.is_testing = FALSE AND m.is_cancelled = FALSE`.
- **Team Attribution:** Always join `session_driver_entries` (`sde`) -> `teams` (`t`) on `(session_key, driver_number)` so mid-season team changes are attributed accurately.
- **Pit-Stop Distinction:** Rank pit crews by stationary `stop_duration_seconds` (`IS NOT NULL`), never `lane_duration_seconds`, and report `lane_duration_seconds` separately where helpful. Never coalesce `NULL` durations to `0`.
- **Top-10 vs. Points:** Label `position BETWEEN 1 AND 10` as **top-10 finishes** (`Q-15`); if also summarizing `points` from `race_results`, expose it in a clearly separate column (`total_points`) rather than conflating the two.
- **Valid Stint Lengths:** Calculate `lap_end - lap_start + 1` **only** when `is_valid_lap_range = TRUE` (non-null bounds and `lap_end >= lap_start`).
- **Observational Caveats:** Weather (`had_rain`) is boolean occurrence (never rainfall volume); strategy stop-count comparisons (`Q-21`) and wet/dry comparisons (`Q-25`) are observational, not causal, and must report sample sizes (`race_count` / `sample_size`).

---

### Detailed Specification of All 26 Analytical Queries

#### Area 1: Race Calendar & Season Exploration (`Q-01`–`Q-07`)

**`Q-01` — 2025 Grand Prix Calendar in Chronological Order**
1. **Business question:** List all 2025 Grand Prix meetings in calendar order with country and circuit name.
2. **SQL objective:** Return the ordered 2025 GP calendar excluding Pre-Season Testing.
3. **Relevant tables:** `meetings` (`m`), optionally `sessions` (`s`) for GP Race start date.
4. **Required joins:** `meetings m` (or `LEFT JOIN sessions s` if returning `race_session_key` for navigation).
5. **Logic:** Filter `m.year = 2025 AND m.is_testing = FALSE AND m.is_cancelled = FALSE`; order by `m.date_start ASC, m.meeting_key ASC`; include `ROW_NUMBER() OVER (ORDER BY m.date_start, m.meeting_key) AS round_number`.
6. **Expected output columns:** `round_number`, `meeting_key`, `meeting_name`, `country_name`, `country_code`, `location`, `circuit_short_name`, `circuit_type`, `date_start`, `date_end`.
7. **Edge cases:** Exclude `Pre-Season Testing` (`is_testing = TRUE`); preserve cancelled flag semantics if an optional flag parameter is added.
8. **Validation criteria:** Returns exactly **24** GP meetings for 2025, starting with Australia and ending with Abu Dhabi.
9. **Test cases:** Verify count = 24, `Pre-Season Testing` absent, `round_number` strictly monotonic `1..24`.

**`Q-02` — Race Weekends by Circuit Type**
1. **Business question:** Count the number of 2025 race weekends by circuit type (permanent vs street/road).
2. **SQL objective:** Aggregate non-testing 2025 GP meetings by `circuit_type`.
3. **Relevant tables:** `meetings` (`m`).
4. **Required joins:** None.
5. **Logic:** Filter `m.year = 2025 AND m.is_testing = FALSE AND m.is_cancelled = FALSE`; group by `COALESCE(NULLIF(TRIM(m.circuit_type), ''), 'Unknown')`; `COUNT(*) AS weekend_count`.
6. **Expected output columns:** `circuit_type`, `weekend_count`.
7. **Edge cases:** Map `NULL`/blank `circuit_type` to `'Unknown'`; keep `'Temporary - Road'` distinct from `'Temporary - Street'` (or document exact OpenF1 categories).
8. **Validation criteria:** Sum of `weekend_count` equals `24`.
9. **Test cases:** Verify sum = 24, no `'Testing'` included, null-handling test yields `'Unknown'`.

**`Q-03` — Sprint Weekends**
1. **Business question:** Identify all 2025 Sprint weekends.
2. **SQL objective:** Find all non-testing meetings that include a session named `'Sprint'`.
3. **Relevant tables:** `meetings` (`m`), `sessions` (`s`).
4. **Required joins:** `JOIN sessions s ON s.meeting_key = m.meeting_key`.
5. **Logic:** Filter `m.year = 2025 AND m.is_testing = FALSE AND s.session_name = 'Sprint' AND s.is_cancelled = FALSE`; select distinct meeting columns ordered by `m.date_start`.
6. **Expected output columns:** `meeting_key`, `meeting_name`, `country_name`, `circuit_short_name`, `sprint_session_key`, `sprint_date_start`.
7. **Edge cases:** Prevent duplicate rows if multiple matching sessions exist (`DISTINCT` or explicit filter on `session_name = 'Sprint'`).
8. **Validation criteria:** Returns the **6** 2025 Sprint weekends (China, Miami/US, Belgium, Austin/US, Brazil, Qatar).
9. **Test cases:** Count = 6; no duplicate `meeting_key`.

**`Q-04` — All Sessions for a Selected Meeting**
1. **Business question:** Get all sessions of a specific meeting (e.g., Monaco Grand Prix).
2. **SQL objective:** Parameterized lookup returning the full weekend schedule for a meeting.
3. **Relevant tables:** `meetings` (`m`), `sessions` (`s`).
4. **Required joins:** `JOIN meetings m ON m.meeting_key = s.meeting_key`.
5. **Logic:** Filter by `:meeting_key` (or case-insensitive `m.meeting_name` match); order by `s.date_start ASC`.
6. **Expected output columns:** `meeting_key`, `meeting_name`, `session_key`, `session_name`, `session_type`, `date_start`, `date_end`, `duration_minutes`, `is_cancelled`.
7. **Edge cases:** Invalid/non-existent `meeting_key` returns empty result set without error.
8. **Validation criteria:** Monaco (`meeting_key = 1261`) returns its full ordered session list (Practice 1–3, Qualifying, Race).
9. **Test cases:** Valid `meeting_key` returns ordered sessions; unknown `meeting_key` returns 0 rows cleanly.

**`Q-05` — Countries Hosting More Than One Grand Prix**
1. **Business question:** Find countries that hosted more than one Grand Prix in 2025.
2. **SQL objective:** Group GP meetings by country and filter `HAVING COUNT(DISTINCT meeting_key) > 1`.
3. **Relevant tables:** `meetings` (`m`).
4. **Required joins:** None.
5. **Logic:** Filter `m.year = 2025 AND m.is_testing = FALSE AND m.is_cancelled = FALSE`; `GROUP BY m.country_name, m.country_code`; `HAVING COUNT(DISTINCT m.meeting_key) > 1`; order by `gp_count DESC, m.country_name ASC`.
6. **Expected output columns:** `country_name`, `country_code`, `gp_count`, `meeting_names` (e.g., `STRING_AGG`).
7. **Edge cases:** Exclude Pre-Season Testing so Bahrain is not miscounted as 2 GPs!
8. **Validation criteria:** Returns Italy (`2`: Imola, Monza) and United States (`3`: Miami, Austin, Las Vegas), and **not** Bahrain.
9. **Test cases:** Assert Italy = 2, United States = 3, Bahrain absent.

**`Q-06` — Longest Grand Prix Race Session Duration**
1. **Business question:** Find the longest Race session using `date_end - date_start`.
2. **SQL objective:** Compute race session duration from UTC timestamps and rank descending.
3. **Relevant tables:** `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `JOIN meetings m ON m.meeting_key = s.meeting_key`.
5. **Logic:** Filter GP Race sessions (`s.session_name = 'Race' AND s.session_type = 'Race' AND NOT s.is_cancelled AND NOT m.is_testing AND NOT m.is_cancelled`) with `s.date_end >= s.date_start`; compute `EXTRACT(EPOCH FROM (s.date_end - s.date_start)) / 60.0` (minutes) and formatted interval; rank or limit `1` (or return full ranked table with top row clearly identifiable).
6. **Expected output columns:** `session_key`, `meeting_key`, `meeting_name`, `country_name`, `date_start`, `date_end`, `duration_minutes`, `duration_interval`.
7. **Edge cases:** Handle ties cleanly (`DENSE_RANK` or deterministic tie-break `s.date_start, s.session_key`); exclude cancelled or invalid `date_end < date_start`.
8. **Validation criteria:** Top duration matches exact `date_end - date_start` in PostgreSQL; all 24 GP races ranked if returning full list.
9. **Test cases:** Verify top row `duration_minutes > 0` and Sprint sessions excluded.

**`Q-07` — Days Since Previous Race (`LAG()` Window Function)**
1. **Business question:** For each 2025 race, show the number of days since the previous race.
2. **SQL objective:** Use `LAG(s.date_start)` over calendar order across the 24 GP Race sessions.
3. **Relevant tables:** `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `JOIN meetings m ON m.meeting_key = s.meeting_key`.
5. **Logic:** Filter GP Race sessions; compute `LAG(s.date_start) OVER (ORDER BY s.date_start, s.session_key)` and `EXTRACT(EPOCH FROM (s.date_start - prev_date_start)) / 86400.0` (or integer calendar day diff `s.date_start::date - prev_date_start::date` — document clearly!). First race returns `NULL`.
6. **Expected output columns:** `round_number`, `session_key`, `meeting_name`, `country_name`, `race_date_utc`, `previous_race_date_utc`, `days_since_previous_race`.
7. **Edge cases:** First race of the season MUST have `NULL` (not `0`); Sprints must NOT be included in the window!
8. **Validation criteria:** 24 rows; row 1 has `days_since_previous_race IS NULL`; China GP (round 2) shows ~7 days after Australia.
9. **Test cases:** Verify row count = 24, round 1 `NULL`, subsequent rows `> 0`.

---

#### Area 2: Race Winners, Drivers, Teams & Results (`Q-08`–`Q-15`)

**`Q-08` — Race Winners in Calendar Order**
1. **Business question:** Show the winner of every 2025 race with the Grand Prix name, driver, and team.
2. **SQL objective:** Join `race_results` (`position = 1`) with calendar, driver, and session-level team metadata.
3. **Relevant tables:** `race_results` (`rr`), `sessions` (`s`), `meetings` (`m`), `session_driver_entries` (`sde`), `drivers` (`d`), `teams` (`t`).
4. **Required joins:** `rr -> s -> m`, `rr -> sde -> d`, `sde -> t`.
5. **Logic:** Filter `rr.position = 1 AND rr.dsq = FALSE` and GP Race session filter; order by `s.date_start ASC`.
6. **Expected output columns:** `round_number`, `session_key`, `meeting_key`, `meeting_name`, `country_name`, `race_date_utc`, `driver_number`, `driver_name`, `name_acronym`, `team_name`, `team_colour`, `number_of_laps`, `duration_seconds`.
7. **Edge cases:** Verify exactly one winner per completed GP race; never join `drivers` directly to a fixed team.
8. **Validation criteria:** 24 rows (one per 2025 GP); zero duplicate `session_key`s.
9. **Test cases:** Row count = 24; distinct `session_key` = 24; Australia winner is `#4` Lando Norris (`McLaren`).

**`Q-09` — Wins Per Driver**
1. **Business question:** Count the number of wins per driver, highest first.
2. **SQL objective:** Aggregate `position = 1` counts across 2025 GP Race sessions per driver.
3. **Relevant tables:** `race_results` (`rr`), `drivers` (`d`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `rr -> d`, `rr -> s -> m`.
5. **Logic:** Filter GP Race sessions and `rr.position = 1 AND rr.dsq = FALSE` (or `LEFT JOIN` all drivers if returning 0-win drivers separately — document whether winners-only or all drivers); `GROUP BY d.driver_number, d.full_name, d.name_acronym`; `ORDER BY wins DESC, d.full_name ASC`.
6. **Expected output columns:** `driver_number`, `full_name`, `name_acronym`, `wins`.
7. **Edge cases:** Exclude Sprint wins; handle ties deterministically.
8. **Validation criteria:** Sum of `wins` across all drivers equals `24`.
9. **Test cases:** `SUM(wins) == 24`; non-negative integers; descending order.

**`Q-10` — Podium Finishes Per Team**
1. **Business question:** Count the number of podium finishes (positions 1 to 3) per team.
2. **SQL objective:** Aggregate top-3 finishes using session-level team membership (`session_driver_entries`).
3. **Relevant tables:** `teams` (`t`), `session_driver_entries` (`sde`), `race_results` (`rr`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `t LEFT JOIN sde -> rr -> s -> m` (so teams with 0 podiums remain visible with `0`!).
5. **Logic:** Count rows where `rr.position BETWEEN 1 AND 3 AND rr.dsq = FALSE` under GP Race filter; group by `t.team_id, t.team_name, t.default_colour`; order by `podium_count DESC, t.team_name ASC`.
6. **Expected output columns:** `team_id`, `team_name`, `team_colour`, `podium_count`, `wins_count`, `second_place_count`, `third_place_count`.
7. **Edge cases:** Include teams with `0` podiums via `LEFT JOIN`; attribute podiums to the team at that session.
8. **Validation criteria:** Sum of `podium_count` across all 10 teams equals `72` (`24 races * 3 podium spots`, barring DSQ adjustments — verify against loaded DB).
9. **Test cases:** 10 teams returned; total podiums reconciled against `race_results WHERE position BETWEEN 1 AND 3`.

**`Q-11` — DNF Detail List & DNF Counts Per Team (Plus DNS/DSQ Separation)**
1. **Business question:** List all DNFs with the race name, and count DNFs per team (most unreliable team).
2. **SQL objective:** Provide (a) detailed DNF race-event list and (b) team reliability aggregation keeping DNF, DNS, and DSQ cleanly separated.
3. **Relevant tables:** `race_results` (`rr`), `session_driver_entries` (`sde`), `drivers` (`d`), `teams` (`t`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `rr -> sde -> d/t`, `rr -> s -> m` (and `LEFT JOIN` from `teams` for the team summary).
5. **Logic:** Detail query filters `rr.dnf = TRUE` under GP Race scope; team summary computes `COUNT(*) FILTER (WHERE rr.dnf)` as `dnf_count`, plus separate `dns_count` and `dsq_count` and `dnf_rate_pct` (`ROUND(100.0 * dnf_count / NULLIF(race_entries, 0), 2)`), ordered by `dnf_count DESC`.
6. **Expected output columns:** Detail: `session_key`, `meeting_name`, `race_date_utc`, `driver_number`, `full_name`, `team_name`, `number_of_laps`, `dnf`, `dns`, `dsq`. Summary: `team_id`, `team_name`, `team_colour`, `race_entries`, `dnf_count`, `dns_count`, `dsq_count`, `dnf_rate_pct`.
7. **Edge cases:** Do not lump `dns` or `dsq` into `dnf_count`; preserve 0-DNF teams if any exist.
8. **Validation criteria:** Sum of `dnf_count` in team summary equals row count of DNF detail query.
9. **Test cases:** Reconcile `SUM(dnf_count)` == `SELECT COUNT(*) FROM race_results WHERE dnf = TRUE`.

**`Q-12` — Drivers Who Raced for More Than One Team in 2025**
1. **Business question:** Find drivers who raced for more than one team in 2025 (`COUNT(DISTINCT team_id) > 1`).
2. **SQL objective:** Identify mid-season team transfers using `session_driver_entries`.
3. **Relevant tables:** `session_driver_entries` (`sde`), `drivers` (`d`), `teams` (`t`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `sde -> d`, `sde -> t`, `sde -> s -> m`.
5. **Logic:** Under GP Race filter, `GROUP BY d.driver_number, d.full_name, d.name_acronym` with `HAVING COUNT(DISTINCT sde.team_id) > 1`; also show `STRING_AGG(DISTINCT t.team_name, ', ' ORDER BY t.team_name)` or chronological team sequence.
6. **Expected output columns:** `driver_number`, `full_name`, `name_acronym`, `team_count`, `teams_list`, `races_entered`.
7. **Edge cases:** Use GP Race sessions consistently; do not rely on a fixed team on `drivers`.
8. **Validation criteria:** Returns car `#22` (Yuki Tsunoda) and `#30` (Liam Lawson) with `Racing Bulls` and `Red Bull Racing`.
9. **Test cases:** Assert `#22` and `#30` appear with `team_count = 2`.

**`Q-13` — Average Finishing Position (Drivers With >= 10 Classified Races)**
1. **Business question:** Calculate the average finishing position of each driver who finished at least 10 races.
2. **SQL objective:** Compute classified-finish counts and `AVG(position)` using documented inclusion rules.
3. **Relevant tables:** `race_results` (`rr`), `drivers` (`d`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `rr -> d`, `rr -> s -> m`.
5. **Logic:** Define classified finish explicitly as `rr.position IS NOT NULL AND rr.dns = FALSE AND rr.dsq = FALSE` (note: also expose `total_entries` and `dnf_count` for transparency; never treat `NULL` position as `0`); `GROUP BY d.driver_number, d.full_name, d.name_acronym`; `HAVING COUNT(*) FILTER (WHERE rr.position IS NOT NULL AND rr.dns = FALSE AND rr.dsq = FALSE) >= 10`; order by `avg_finishing_position ASC`.
6. **Expected output columns:** `driver_number`, `full_name`, `name_acronym`, `classified_races`, `total_races_entered`, `avg_finishing_position`, `best_finish`, `worst_finish`.
7. **Edge cases:** Drivers with `< 10` classified finishes (e.g., mid-season substitutes) excluded by `HAVING`; `NULL` positions never coerced to `0`.
8. **Validation criteria:** Every returned driver has `classified_races >= 10` and `avg_finishing_position BETWEEN 1.0 AND 20.0`.
9. **Test cases:** Verify `MIN(classified_races) >= 10`, null-exclusion check on a fixture with `position = NULL`.

**`Q-14` — Race History of a Specific Driver**
1. **Business question:** Get all race results of a specific driver (e.g., Nico Hülkenberg, car number `27`).
2. **SQL objective:** Parameterized driver race-by-race history showing team at each race, position, laps, gap, and status flags.
3. **Relevant tables:** `race_results` (`rr`), `session_driver_entries` (`sde`), `drivers` (`d`), `teams` (`t`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `rr -> sde -> d/t`, `rr -> s -> m`.
5. **Logic:** Filter by `:driver_number` (and support search/lookup by name in `src/analytics/`) under GP Race scope; order by `s.date_start ASC`.
6. **Expected output columns:** `round_number`, `session_key`, `meeting_name`, `country_name`, `race_date_utc`, `driver_number`, `full_name`, `team_name`, `team_colour`, `position`, `number_of_laps`, `points`, `gap_to_leader_raw`, `dnf`, `dns`, `dsq`.
7. **Edge cases:** Preserve `position IS NULL` for DNF/DNS; show accurate per-race `team_name` for `#22`/`#30`; unknown `driver_number` returns 0 rows cleanly.
8. **Validation criteria:** Driver `#27` returns 24 ordered race rows; driver `#30` shows `Red Bull Racing` in early rounds and `Racing Bulls` afterward.
9. **Test cases:** Valid `driver_number = 27`, team-switch `driver_number = 30`, invalid `driver_number = -1` (0 rows).

**`Q-15` — Top-10 Finishes Per Team**
1. **Business question:** Count top-10 (points-scoring) finishes per team.
2. **SQL objective:** Count `position BETWEEN 1 AND 10` per team (using session-level `sde`), explicitly labeled as `top_10_finishes`, alongside separate `total_points` from `race_results.points`.
3. **Relevant tables:** `teams` (`t`), `session_driver_entries` (`sde`), `race_results` (`rr`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `t LEFT JOIN sde -> rr -> s -> m`.
5. **Logic:** Under GP Race filter, `COUNT(*) FILTER (WHERE rr.position BETWEEN 1 AND 10 AND rr.dsq = FALSE) AS top_10_finishes` and `COALESCE(SUM(rr.points), 0) AS total_gp_points`; order by `top_10_finishes DESC, total_gp_points DESC, t.team_name ASC`.
6. **Expected output columns:** `team_id`, `team_name`, `team_colour`, `top_10_finishes`, `total_gp_points`.
7. **Edge cases:** Keep `top_10_finishes` and `total_gp_points` clearly distinguished; preserve teams with `0` via `LEFT JOIN`.
8. **Validation criteria:** Sum of `top_10_finishes` matches `SELECT COUNT(*) FROM race_results WHERE position BETWEEN 1 AND 10 AND dsq = FALSE`.
9. **Test cases:** 10 teams returned; sum reconciled against `race_results`.

---

#### Area 3: Pit Stops & Tyre Strategies (`Q-16`–`Q-22`)

**`Q-16` — 10 Fastest Pit Stops of the Season**
1. **Business question:** Find the 10 fastest pit stops of the season (lowest `stop_duration_seconds`), with driver, team, and race.
2. **SQL objective:** Rank valid stationary pit stops ascending (`stop_duration_seconds IS NOT NULL`), returning top 10 (plus filterable leaderboard support).
3. **Relevant tables:** `pit_stops` (`ps`), `session_driver_entries` (`sde`), `drivers` (`d`), `teams` (`t`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `ps -> sde -> d/t`, `ps -> s -> m`.
5. **Logic:** Filter GP Race scope and `ps.stop_duration_seconds IS NOT NULL AND ps.stop_duration_seconds > 0`; order by `ps.stop_duration_seconds ASC, ps.lane_duration_seconds ASC NULLS LAST, ps.pit_stop_id ASC`; `LIMIT 10`.
6. **Expected output columns:** `pit_rank`, `pit_stop_id`, `session_key`, `meeting_name`, `race_date_utc`, `driver_number`, `full_name`, `team_name`, `team_colour`, `lap_number`, `stop_duration_seconds`, `lane_duration_seconds`.
7. **Edge cases:** Must exclude `stop_duration_seconds IS NULL` (drive-throughs!); never rank by `lane_duration_seconds`.
8. **Validation criteria:** Exactly 10 rows; `stop_duration_seconds` non-null and monotonically non-decreasing; all `< lane_duration_seconds`.
9. **Test cases:** Verify no `NULL` `stop_duration_seconds`, count = 10, `stop_duration_seconds <= lane_duration_seconds`.

**`Q-17` — Average Stationary Pit Stop Time Per Team & Crew Ranking**
1. **Business question:** Calculate the average pit stop time per team and rank the pit crews.
2. **SQL objective:** Aggregate `AVG(ps.stop_duration_seconds)` per team with measured stop count and `RANK()`/`DENSE_RANK()` window function.
3. **Relevant tables:** `teams` (`t`), `session_driver_entries` (`sde`), `pit_stops` (`ps`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `t LEFT JOIN sde -> ps -> s -> m`.
5. **Logic:** Filter `ps.stop_duration_seconds IS NOT NULL` under GP Race scope; compute `COUNT(ps.stop_duration_seconds) AS measured_stop_count`, `ROUND(AVG(ps.stop_duration_seconds), 3) AS avg_stop_duration_seconds`, `ROUND(AVG(ps.lane_duration_seconds), 3) AS avg_lane_duration_seconds`, and `RANK() OVER (ORDER BY AVG(ps.stop_duration_seconds) ASC)` (apply/document a minimum sample threshold, e.g., `measured_stop_count >= 10` for ranked crews).
6. **Expected output columns:** `crew_rank`, `team_id`, `team_name`, `team_colour`, `measured_stop_count`, `avg_stop_duration_seconds`, `min_stop_duration_seconds`, `avg_lane_duration_seconds`.
7. **Edge cases:** Missing `stop_duration_seconds` excluded from `AVG` (never treated as `0`); minimum sample threshold disclosed.
8. **Validation criteria:** All 10 teams evaluated; `measured_stop_count` sums to `SELECT COUNT(*) FROM pit_stops WHERE stop_duration_seconds IS NOT NULL`.
9. **Test cases:** Verify `SUM(measured_stop_count)` matches total non-null stationary stops; ordering ascending.

**`Q-18` — Pit Stops Per Race (Highest-Stop Race)**
1. **Business question:** Count the total pit stops in each race and find the race with the most stops.
2. **SQL objective:** Count pit records per GP race session, distinguishing total pit-lane events (`COUNT(ps.pit_stop_id)`) and stationary stops (`COUNT(ps.stop_duration_seconds)`).
3. **Relevant tables:** `sessions` (`s`), `meetings` (`m`), `pit_stops` (`ps`).
4. **Required joins:** `s -> m`, `LEFT JOIN pit_stops ps ON ps.session_key = s.session_key`.
5. **Logic:** Filter GP Race scope; group by `s.session_key, m.meeting_name, m.country_name, s.date_start`; compute `COUNT(ps.pit_stop_id) AS total_pit_records` and `COUNT(ps.stop_duration_seconds) AS stationary_stop_count`; order by `total_pit_records DESC`.
6. **Expected output columns:** `session_key`, `meeting_name`, `country_name`, `race_date_utc`, `total_pit_records`, `stationary_stop_count`.
7. **Edge cases:** `LEFT JOIN` ensures races with 0 stops still appear as `0`; clearly distinguish pit-lane transits vs stationary box stops.
8. **Validation criteria:** 24 rows; `SUM(total_pit_records) == 821`.
9. **Test cases:** Row count = 24; `SUM(total_pit_records) == 821`.

**`Q-19` — Most Used Tyre Compound in Each Race**
1. **Business question:** Find the most used tyre compound in each race.
2. **SQL objective:** Rank compounds per race using a CTE + window function (`RANK()`) for **both** stint count and total valid laps (`lap_end - lap_start + 1` where `is_valid_lap_range = TRUE`), avoiding ambiguity between the two metrics.
3. **Relevant tables:** `tyre_stints` (`ts`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `ts -> s -> m`.
5. **Logic:** Filter GP Race scope and `ts.compound IS NOT NULL`; aggregate per `(s.session_key, ts.compound)`: `COUNT(*) AS stint_count`, `SUM(CASE WHEN ts.is_valid_lap_range THEN ts.lap_end - ts.lap_start + 1 ELSE 0 END) AS total_valid_laps`; rank with `RANK() OVER (PARTITION BY s.session_key ORDER BY total_valid_laps DESC, stint_count DESC)` (and expose top rank(s) cleanly, handling ties!).
6. **Expected output columns:** `session_key`, `meeting_name`, `race_date_utc`, `compound`, `stint_count`, `total_valid_laps`, `usage_rank_by_laps`, `usage_rank_by_stints`.
7. **Edge cases:** Ties between compounds; `is_valid_lap_range = FALSE` rows must not contribute negative laps!
8. **Validation criteria:** Covers all 24 races; `total_valid_laps >= 0` for every row.
9. **Test cases:** Verify all 24 races represented; no negative lap totals on sessions `9693` and `9979`.

**`Q-20` — Longest Tyre Stint of the Season**
1. **Business question:** Find the longest stint of the season (`lap_end - lap_start + 1`) with driver, compound, and race.
2. **SQL objective:** Compute valid stint lengths (`is_valid_lap_range = TRUE`) and rank descending.
3. **Relevant tables:** `tyre_stints` (`ts`), `session_driver_entries` (`sde`), `drivers` (`d`), `teams` (`t`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `ts -> sde -> d/t`, `ts -> s -> m`.
5. **Logic:** Filter GP Race scope and `ts.is_valid_lap_range = TRUE`; compute `ts.lap_end - ts.lap_start + 1 AS stint_length_laps`; order by `stint_length_laps DESC, ts.session_key ASC`.
6. **Expected output columns:** `stint_rank`, `session_key`, `meeting_name`, `race_date_utc`, `driver_number`, `full_name`, `team_name`, `stint_number`, `compound`, `lap_start`, `lap_end`, `stint_length_laps`, `tyre_age_at_start`.
7. **Edge cases:** Must exclude the 9 rows where `is_valid_lap_range = FALSE`; handle ties with `DENSE_RANK`/`RANK`.
8. **Validation criteria:** Every `stint_length_laps >= 1` and `<=` race lap distance.
9. **Test cases:** Top stint length positive and realistic; zero invalid-range rows returned.

**`Q-21` — Pit-Stop Count Strategy Comparison (1-Stop vs 2-Stop vs 3+-Stop)**
1. **Business question:** Count the stops each driver made in each race, then compare the average finishing position of 1-stop vs 2-stop vs 3+-stop strategies.
2. **SQL objective:** Compute per-driver per-race stop counts (from `pit_stops` or `stints - 1` — use `pit_stops` stationary stops/records and document explicitly!), join to `race_results`, bucket with `CASE` (`0-stop`, `1-stop`, `2-stop`, `3+-stop`), and aggregate classified finishing positions with sample sizes.
3. **Relevant tables:** `race_results` (`rr`), `pit_stops` (`ps`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `rr -> s -> m`, `LEFT JOIN` pre-aggregated `pit_stops` per `(session_key, driver_number)` (so 0-stop drivers aren't dropped!).
5. **Logic:** Per `(rr.session_key, rr.driver_number)`, compute `COALESCE(pit_agg.stop_count, 0)` (documenting whether `stop_duration_seconds IS NOT NULL` or all pit records are used; recommend stationary stops `COUNT(ps.stop_duration_seconds)` so SC drive-throughs aren't counted as tyre-stop strategies, or expose both!). Bucket into `'0-stop'`, `'1-stop'`, `'2-stop'`, `'3+-stop'`; compute `COUNT(*) AS total_entries`, `COUNT(rr.position) AS classified_count`, `ROUND(AVG(rr.position), 2) AS avg_classified_position`, `COUNT(*) FILTER (WHERE rr.dnf) AS dnf_count`.
6. **Expected output columns:** `strategy_group`, `total_entries`, `classified_count`, `dnf_count`, `avg_classified_position`.
7. **Edge cases:** 0-stop / DNS / lap-1 DNF rows; `NULL` position excluded from `AVG(rr.position)`; observational caveat documented.
8. **Validation criteria:** `SUM(total_entries) == 479`; all `avg_classified_position` between `1.0` and `20.0`.
9. **Test cases:** Verify `SUM(total_entries) == 479` and zero `NULL` strategy groups.

**`Q-22` — Opening Tyre Compound of Each Race Winner**
1. **Business question:** Find which tyre compound each race winner started on (`stint_number = 1` of the driver in `position = 1`).
2. **SQL objective:** Join race winners (`position = 1`) to `tyre_stints` (`stint_number = 1`).
3. **Relevant tables:** `race_results` (`rr`), `tyre_stints` (`ts`), `session_driver_entries` (`sde`), `drivers` (`d`), `teams` (`t`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `rr -> s -> m`, `rr -> sde -> d/t`, `LEFT JOIN tyre_stints ts ON ts.session_key = rr.session_key AND ts.driver_number = rr.driver_number AND ts.stint_number = 1`.
5. **Logic:** Filter `rr.position = 1 AND rr.dsq = FALSE` and GP Race scope; use `COALESCE(ts.compound, 'Not Available') AS opening_compound`; order by `s.date_start ASC`.
6. **Expected output columns:** `round_number`, `session_key`, `meeting_name`, `race_date_utc`, `driver_number`, `full_name`, `team_name`, `opening_compound`, `tyre_age_at_start`.
7. **Edge cases:** Missing `stint_number = 1` must render `'Not Available'` rather than dropping the winner row (`LEFT JOIN`).
8. **Validation criteria:** Exactly 24 rows (one per 2025 race winner).
9. **Test cases:** Count = 24; Australia winner (`#4` Norris) started on `INTERMEDIATE`.

---

#### Area 4: Weather & Race Conditions (`Q-23`–`Q-26`)

**`Q-23` — 5 Hottest Races of the Season by Average Track Temperature**
1. **Business question:** List the 5 hottest races of the season by average track temperature.
2. **SQL objective:** Rank `race_weather_summary` by `avg_track_temp DESC` with observation coverage.
3. **Relevant tables:** `race_weather_summary` (`rw`), `sessions` (`s`), `meetings` (`m`).
4. **Required joins:** `rw -> s -> m`.
5. **Logic:** Filter GP Race scope; order by `rw.avg_track_temp DESC, rw.max_track_temp DESC`; `LIMIT 5`.
6. **Expected output columns:** `heat_rank`, `session_key`, `meeting_name`, `country_name`, `race_date_utc`, `avg_track_temp`, `max_track_temp`, `avg_air_temp`, `avg_humidity`, `observation_count`.
7. **Edge cases:** Ties in `avg_track_temp` broken deterministically by `max_track_temp DESC, s.date_start ASC`.
8. **Validation criteria:** 5 rows; descending `avg_track_temp`; `observation_count > 0`.
9. **Test cases:** Count = 5; monotonic descending `avg_track_temp`.

**`Q-24` — Wet Races & Total Pit Stops**
1. **Business question:** List all races that had rain, with the total number of pit stops in each.
2. **SQL objective:** Filter `rw.had_rain = TRUE` and join aggregated `pit_stops` counts per race.
3. **Relevant tables:** `race_weather_summary` (`rw`), `sessions` (`s`), `meetings` (`m`), `pit_stops` (`ps`).
4. **Required joins:** `rw -> s -> m`, `LEFT JOIN` pit-stop counts aggregated by `session_key`.
5. **Logic:** Filter `rw.had_rain = TRUE` and GP Race scope; expose both `total_pit_records` and `stationary_stop_count`, plus `observation_count`; order by `s.date_start ASC`.
6. **Expected output columns:** `session_key`, `meeting_name`, `country_name`, `race_date_utc`, `avg_air_temp`, `avg_track_temp`, `avg_humidity`, `observation_count`, `total_pit_records`, `stationary_stop_count`.
7. **Edge cases:** Races with `had_rain = TRUE` and 0 stops preserved via `LEFT JOIN`.
8. **Validation criteria:** Australia (`9693`) included; counts match `Q-18`.
9. **Test cases:** All returned rows have `had_rain = TRUE`; counts reconcile with `Q-18`.

**`Q-25` — Average Pit Stops: Wet vs. Dry Races**
1. **Business question:** Compare the average number of pit stops in wet races vs dry races.
2. **SQL objective:** Group all 24 GP races by `rw.had_rain` (`Wet` vs `Dry`) using a per-race pit-count CTE, reporting race count, total stops, and average stops per race.
3. **Relevant tables:** `race_weather_summary` (`rw`), `sessions` (`s`), `meetings` (`m`), `pit_stops` (`ps`).
4. **Required joins:** Per-race CTE joining `rw -> s -> m` and `LEFT JOIN` aggregated `pit_stops`.
5. **Logic:** Group by `CASE WHEN rw.had_rain THEN 'Wet' ELSE 'Dry' END`; compute `COUNT(*) AS race_count`, `SUM(total_pit_records)`, `ROUND(AVG(total_pit_records), 2) AS avg_pit_records_per_race`, `SUM(stationary_stop_count)`, `ROUND(AVG(stationary_stop_count), 2) AS avg_stationary_stops_per_race`.
6. **Expected output columns:** `weather_condition`, `race_count`, `total_pit_records`, `avg_pit_records_per_race`, `total_stationary_stops`, `avg_stationary_stops_per_race`.
7. **Edge cases:** Do not average over pit-stop rows directly (must aggregate to race grain first, then average across races!); disclose observational caveat.
8. **Validation criteria:** `SUM(race_count) == 24`; `SUM(total_pit_records) == 821`.
9. **Test cases:** Verify `SUM(race_count) == 24` and averages equal `total / race_count`.

**`Q-26` — Pit Stops by Track Temperature Band (`CASE`)**
1. **Business question:** Group races into track temperature bands (below 30°C, 30–40°C, above 40°C) using `CASE` and show the average pit stops per band.
2. **SQL objective:** Bucket per-race `avg_track_temp` using `CASE` (`< 30.0`, `>= 30.0 AND <= 40.0`, `> 40.0`) on a per-race pit-count CTE.
3. **Relevant tables:** `race_weather_summary` (`rw`), `sessions` (`s`), `meetings` (`m`), `pit_stops` (`ps`).
4. **Required joins:** Per-race CTE joining `rw -> s -> m` and `LEFT JOIN` aggregated `pit_stops`.
5. **Logic:** Define explicit inclusive middle band boundaries: `WHEN rw.avg_track_temp < 30.0 THEN 'Below 30°C'`, `WHEN rw.avg_track_temp <= 40.0 THEN '30-40°C'`, `ELSE 'Above 40°C'`; compute `race_count`, `total_pit_records`, `avg_pit_records_per_race`, `total_stationary_stops`, `avg_stationary_stops_per_race`.
6. **Expected output columns:** `temp_band`, `band_order`, `race_count`, `total_pit_records`, `avg_pit_records_per_race`, `total_stationary_stops`, `avg_stationary_stops_per_race`.
7. **Edge cases:** Aggregate to race grain first before `AVG`; exact `30.0` and `40.0` fall cleanly into `'30-40°C'`.
8. **Validation criteria:** `SUM(race_count) == 24`; `SUM(total_pit_records) == 821`.
9. **Test cases:** Verify boundary values (`29.9`, `30.0`, `40.0`, `40.1`), `SUM(race_count) == 24`.

---

### Additional P3 Contract Support for P4 Streamlit Pages
To ensure Nilakshi's P4 Streamlit UI has zero direct SQL duplication, Mansi should also provide clean, reusable views/queries in `sql/views.sql` and typed query helpers in `src/analytics/` for the 5 planned pages:
1. **Season Dashboard:** Season summary KPIs (`total_races`, `unique_winners`, `total_stationary_stops`, `total_pit_records`, `fastest_stop_seconds` + holder) and `Q-08` winners table.
2. **Race Explorer:** Grand Prix selector list (`Q-01` with `session_key`), full race classification (ordered by `position NULLS LAST, number_of_laps DESC`), race pit stops, race weather summary, and race tyre stints (for horizontal stint chart).
3. **Driver Profile:** Driver selector list (`drivers`), driver KPIs (wins, podiums, DNFs, average classified position, races entered), and `Q-14` race-by-race history.
4. **Team Comparison:** Multi-team comparison metrics (`podiums`, `top_10_finishes`, `total_gp_points`, `dnf_count`, `measured_stop_count`, `avg_stop_duration_seconds`, `team_colour`).
5. **Pit Wall Leaderboards:** Parameterized leaderboards for fastest stationary stops, longest valid stints, and pit stops per race with optional filters (`session_key`, `driver_number`, `team_name`, `compound`).

---

## D. Implementation Requirements & Boundaries

### Authoritative File Organization for P3
Create and maintain only Mansi's owned files:
- `sql/views.sql`: Idempotent `CREATE OR REPLACE VIEW` definitions for core analytical building blocks (e.g., `v_gp_race_sessions`, `v_race_classification`, `v_pit_stop_details`, `v_tyre_stint_details`, `v_race_pit_weather_summary`).
- `sql/queries.sql`: Well-commented, named SQL queries covering `Q-01` through `Q-26` (and UI contract queries).
- `src/analytics/__init__.py` and modular Python analytics query-runner module(s) (e.g., `src/analytics/queries.py`, `src/analytics/contracts.py`) using `SQLAlchemy` parameterized queries (`text(...)` with bound params — never string interpolation!) returning typed records / Pandas DataFrames.
- `docs/query_catalogue.md`: Documented SQL metric contract for Nilakshi (`query_name`, `parameters`, `output_columns`, `sort_order`, `null_policy`, `caveats`).
- `tests/unit/` and `tests/integration/`: Automated tests validating every analytical query and contract.

### Strict Rules
- **Inspect first:** Run read-only queries against `apexline` (`127.0.0.1:5433`) to verify real 2025 values before finalizing views/queries.
- **Do NOT modify** `sql/schema.sql`, `src/config.py`, `src/ingestion/*`, `src/transformation/*`, `src/validation/*`, `src/database/*`, or `docker-compose.yml`.
- **Do NOT duplicate** ingestion or ETL transformation logic inside `src/analytics/`.
- **Do NOT start P4** (`app/` Streamlit files) or modify Nilakshi's/Harsh's deliverables.
- **Do NOT hardcode** driver numbers, session keys, or race names inside reusable views/functions (use parameters with sensible defaults only in test/demo calls).

---

## E. Mandatory Testing Requirements for P3

Mansi's phase is **not** complete just because SQL files exist. Write and execute automated `pytest` tests covering:
1. **View & Query Execution:** Apply `sql/views.sql` idempotently on PostgreSQL 16 and execute all `Q-01`–`Q-26` queries against the live 2025 database.
2. **Result Correctness & Spot Checks:** Reconcile totals against known 2025 ground truth (`24` GP meetings, `6` Sprint weekends, `24` race winners, `479` results, `821` pit records, `1,318` stints, `#22` and `#30` multi-team drivers, Australia winner `#4` Norris on `INTERMEDIATE`).
3. **NULL & Edge-Case Handling:** Verify `stop_duration_seconds IS NULL` drive-throughs are excluded from pit-crew averages/fastest-stop rankings, `is_valid_lap_range = FALSE` stints are excluded from stint-length calculations, `position IS NULL` is never coerced to `0`, and `Q-07` `LAG()` returns `NULL` for Round 1.
4. **Window Functions, Joins & Aggregations:** Validate `LAG()`, `RANK()`/`DENSE_RANK()`, `ROW_NUMBER()`, `CASE` temperature bands (`30.0`/`40.0` boundaries), and `LEFT JOIN` zero-count preservation (`Q-10`, `Q-11`, `Q-15`, `Q-18`).
5. **Empty-Result & Parameterized Filter Handling:** Querying non-existent `session_key`, `driver_number`, `team_name`, or `compound` returns clean empty results without crashing or SQL injection risk.
6. **Full Regression Suite:** Re-run **all** existing `P0`–`P2` unit and integration tests (`pytest`) and confirm 100% pass rate with zero regressions.

---

## F. P3 Completion Criteria & Stop Rule

Phase P3 is complete **only** when all of the following are true:
- All 26 analytical requirements (`Q-01`–`Q-26`) and P4 UI contract views/helpers are implemented in `sql/views.sql`, `sql/queries.sql`, and `src/analytics/`.
- All queries execute cleanly against PostgreSQL 16 (`apexline`) and results are reconciled against the real 2025 dataset.
- All P3 unit/integration tests and P0–P2 regression tests pass (`pytest`).
- `docs/query_catalogue.md` and `docs/team_execution/PROJECT_PHASE_TRACKER.md` are updated (`P3` set to `READY FOR REVIEW`).
- No critical or high-severity defects remain.
- A formal P3 handover report is prepared for Devansh and Nilakshi.

### Mandatory AI Stop Instruction

> **After completing all assigned P3 work, update the central project phase tracker, mark P3 as READY FOR REVIEW, provide the full test report and STOP. Do not begin P4, modify Nilakshi's responsibilities or implement the Streamlit application. Wait for explicit Gate G3 approval from Devansh.**
