# ApexLine — Document Reconciliation & Technical Baseline (P0)

**Document Status:** Baseline Established (Phase P0)  
**Primary Owner:** Devansh (Project Coordinator & Data Foundation)  
**Source Documents Audited:**
1. `F1 Pit Wall Analytics - Final DA Project.pdf` (13 pages — original functional specification)
2. `Business Analysis and Requirements.docx` (`APL-BA-001` v1.0 — product requirements & acceptance criteria)
3. `System Architecture and Implementation Plan.docx` (`APL-TECH-001` v1.0 — architecture, ER model, SDLC & gates)
4. Live OpenF1 `/v1` API verification (`year=2025` smoke test on `meetings`, `sessions`, and Australia GP `session_key=9693`)

---

## 1. Cross-Document & API Reconciliation

| Area | Original PDF | BA (`APL-BA-001`) | Tech Plan (`APL-TECH-001`) | Verified OpenF1 2025 Payload & Baseline Decision |
| :--- | :--- | :--- | :--- | :--- |
| **BA Document Filename** | N/A | `Business Analysis and Requirements.docx` | References BA spec | Minor naming note: repository file is `Business Analysis and Requirements.docx` (without "Specification" in filename). |
| **Database Engine** | MySQL / PostgreSQL | Recommends PostgreSQL | Recommends PostgreSQL (`TIMESTAMPTZ`, `ON CONFLICT`) | **Decision: PostgreSQL.** Avoid dialect mixing. **Prerequisite for P2:** PostgreSQL is not currently running locally (`psql` absent, Docker daemon stopped); must be started/configured via `.env` before P2 load. |
| **Race Session Filtering** | Starter snippet queries `sessions?year=2025&session_name=Race` | Identify every 2025 Race session; preserve `is_cancelled` | Filter `session_name`/`session_type` indicating Race; exclude testing from GP experience | **Critical API finding:** `/v1/sessions?year=2025` returns **123** sessions, including **30** with `session_type="Race"` (**24** `session_name="Race"` + **6** `session_name="Sprint"`). Filtering must require `session_name == "Race"` (and non-testing meeting, `is_cancelled == False`) for Grand Prix races. |
| **Meetings Attributes** | `meeting_key`, `meeting_name`, `country_name`, `country_code`, `location`, `circuit_short_name`, `circuit_type`, `date_start`, `year` | Exclude testing from GP calendar; flag cancelled events | Adds `circuit_key`, `date_end`, `meeting_official_name` | **Verified:** `/v1/meetings?year=2025` returns **25** rows (`1` Pre-Season Testing `meeting_key=1253` + `24` GP meetings), all with `circuit_type` in `{'Permanent', 'Temporary - Street', 'Temporary - Road'}`, plus `date_end` and `is_cancelled`. |
| **Driver–Team Mapping** | `team_name` placed on `Race_Results`; `Teams` keyed by `team_name` | Preserve team affiliation at race/session level (`FR-06`) | `teams(team_id)` + `session_driver_entries(session_key, driver_number)` bridge | **Follow Tech Plan:** Store session-level `team_id` in `session_driver_entries` so mid-season team changes are captured cleanly without repeating team attributes on every fact row. |
| **Session Result (`points` & `gap_to_leader`)** | `gap_to_leader VARCHAR(20)`; states no points column | States `/session_result` does not provide points; label as top-10 finishes | Keep `gap_to_leader_raw` TEXT + nullable `gap_to_leader_seconds`; label as top-10 finishes | **API Discrepancy Found:** Live `/v1/session_result?session_key=9693` **does** return `"points": 25.0` (and `0.0` for DNF/DNS) as well as `"duration"` (nullable float). Recommend keeping `Q-15` labeled as "top-10 finishes" per BA/Tech Plan and capturing `points` as an optional nullable numeric column in `race_results` during P2 after team sign-off. |
| **Pit Stop Durations** | `pit_duration DECIMAL(6,3)`, `stop_duration DECIMAL(5,2)` | Distinguish `lane_duration` from `stop_duration` (`FR-11`, `BR-03`) | Use `lane_duration` (since `pit_duration` is deprecated) and `stop_duration` separately; natural unique key `(session_key, driver_number, lap_number, date_utc)` | **Verified:** In `session_key=9693`, `pit_duration == lane_duration` on all 82 rows, while 48 SC pit-lane drive-throughs have `stop_duration = None` and only 34 have stationary times. Recommend widening `DECIMAL(6,3)`/`DECIMAL(5,2)` to `NUMERIC(10,3)` in P2 to prevent overflow during red-flag pit lane stops (>999s). |
| **Tyre Stints PK** | `stint_id AUTO_INCREMENT` | Natural key `session_key + driver_number + stint_number` | Composite PK `(session_key, driver_number, stint_number)` | **Follow Tech Plan:** Composite PK prevents duplicate stints on idempotent reruns. Verified 106 unique `(session_key, driver_number, stint_number)` rows in `session_key=9693`. |
| **Weather Rainfall & Coverage** | `avg_air_temp`, `avg_track_temp`, `max_track_temp`, `avg_humidity`, `had_rain` | `had_rain` boolean; rainfall is occurrence, not volume | Add `observation_count`, `first_observation_utc`, `last_observation_utc` | **Verified:** `/v1/weather` returns integer `rainfall` (`0` or `1`). Normalize `any(rainfall > 0)` to boolean `had_rain` and store observation coverage counts/timestamps. |
| **API Rate Limits** | Hardcoded `time.sleep(2.1)` (30 req/min) | Configurable pacing; verify against current docs | Configurable `REQUEST_DELAY_SECONDS` + bounded exponential backoff | **Verified:** OpenF1 free tier allows 3 req/sec and 30 req/min for historical endpoints (2023+). Use configurable pacing (`2.1s` default) plus bounded retries on `429`/`5xx`/timeouts and local snapshot reuse. |

---

## 2. Material Discrepancies & Recommendations Requiring Attention

1. **PostgreSQL Availability (Blocking for P2, Not P1):**
   - Both planning documents standardize on PostgreSQL, and `psycopg` (`3.3.8`) + `SQLAlchemy` (`2.1.8`) are installed in Python.
   - However, no PostgreSQL server is installed or running on the local machine (`psql` absent, port `5432` closed, Docker Desktop daemon not running).
   - **Recommendation:** Complete P0 and P1 (raw API capture, validation, and unit tests) first, then start a local PostgreSQL instance (e.g., via Docker Desktop or PostgreSQL installer) or configure a hosted PostgreSQL `DATABASE_URL` in `.env` before executing P2 database creation and curated loading.
2. **`/v1/session_result` Returns `points`:**
   - BA (`APL-BA-001`) and Tech Plan (`APL-TECH-001`) assume OpenF1 `/session_result` does not include `points`, whereas live 2025 payloads include `points` (float).
   - **Recommendation:** Keep "top-10 finishes" semantics in `Q-15` for consistency with the baseline, and add `points` (`NUMERIC(5,1) NULL`) to `race_results` in P2 if approved at the P2 schema gate.
3. **Pit Duration Precision:**
   - The PDF's `DECIMAL(6,3)` / `DECIMAL(5,2)` caps values below `1000` seconds, which can fail on red-flag pit lane stops.
   - **Recommendation:** Use `NUMERIC(10,3)` in `pit_stops` during P2.

---

## 3. Approved Baseline Assumptions (Minor Matters)

- Target season is strictly `2025` (`OPENF1_TARGET_YEAR=2025`).
- `data/raw/` and `data/processed/` remain local and git-ignored so raw API snapshots and run manifests can be reused offline without repeated API calls.
- Existing `README.md` and root documents (`Business Analysis and Requirements.docx`, `System Architecture and Implementation Plan.docx`, `F1 Pit Wall Analytics - Final DA Project.pdf`) remain untouched until sufficient implemented functionality justifies updating `README.md`.
