# ApexLine — AI-Assisted Simulated User Acceptance Walkthrough

**Testing Agent:** AI-assisted automated browser walkthrough (Playwright)  
**Primary Live Target:** `https://apexline-zjlr.onrender.com` (Render Free instance backed by Neon PostgreSQL 18.7, `Apexline`, `production` branch, runtime role `apexline_app`)  
**Disposable Outage Target (UAT-04 Steps 5–6):** Local isolated Docker PostgreSQL 16 (`apexline-postgres-final-qa`, `127.0.0.1:5543`) paired with local Streamlit (`127.0.0.1:8622`)  
**Walkthrough Date:** `2026-12-13` (live Render steps executed `2026-12-12T19:07Z`–`19:16Z` UTC / `2026-12-13 00:37`–`00:46` IST; disposable DB outage/recovery steps executed `2026-12-13T05:14Z`–`05:15Z` UTC / `10:44`–`10:45` IST)  
**Browser & Viewport:** Playwright `chromium` (headless Google Chrome on Windows 11), `1440×900` desktop viewport (responsive tablet `768×1024` and mobile `390×844` previously verified `0` horizontal overflow in [`assets/screenshots/final-release-qa/`](../../assets/screenshots/final-release-qa))

---

## 1. Purpose, Scope & Integrity Notice

This report documents a **simulated user-acceptance walkthrough** executed across all four scenarios defined in [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md) (`UAT-01` through `UAT-04`).

> **Explicit Integrity Statement:**  
> This walkthrough is **AI-assisted automated browser testing (Playwright)**—it is **not** independent human user acceptance testing. No fictional human reviewers, personas, signatures, or human review dates have been created or claimed. *(Historical pre-closeout note: as of this pre-merge pass, human UAT and Gate `G5` were still pending; project-owner human UAT `28/28 PASS` and Gate `G5` approval were subsequently completed by **Devansh Sharma** on `2026-12-13` in [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md) and [`PROJECT_PHASE_TRACKER.md`](../team_execution/PROJECT_PHASE_TRACKER.md).)*

---

## 2. Executive Scenario Summary

| Scenario | Focus | Environment Used | Steps Passed / Total | Status | Evidence Captures |
|---|---|---|---:|---|---|
| **UAT-01** | F1 enthusiast (Season Dashboard & 3 Grand Prix races) | Live Render (`https://apexline-zjlr.onrender.com`) | `9 / 9` | **PASS (Simulated)** | `01`–`04` in `assets/screenshots/simulated-uat/` |
| **UAT-02** | Driver transfers (`#30`, `#22`) & Team Comparison | Live Render (`https://apexline-zjlr.onrender.com`) | `6 / 6` | **PASS (Simulated)** | `05`–`08` in `assets/screenshots/simulated-uat/` |
| **UAT-03** | Pit Wall filtering, longest stints & Strategy/Weather Context | Live Render (`https://apexline-zjlr.onrender.com`) | `6 / 6` | **PASS (Simulated)** | `09`–`11` in `assets/screenshots/simulated-uat/` |
| **UAT-04** | Navigation clarity, units, refresh, SVG fallback & DB outage/recovery | Steps 1–4, 7 on Live Render; Steps 5–6 on Disposable Docker PG16 (`5543`) | `7 / 7` | **PASS (Simulated)** | `12`, `12b`, `13`, `14` in `assets/screenshots/simulated-uat/` |

- **Browser console errors / uncaught page errors across live walkthrough:** `0` (`consoleErrors: []`).

---

## 3. Scenario-by-Scenario Walkthrough

### UAT-01: F1 Enthusiast Explores Season Dashboard & Three Races

| Step | Action | Expected Behavior | Actual Observed Behavior | Status | Evidence |
|---:|---|---|---|---|---|
| 1 | Open **Season Dashboard** (`https://apexline-zjlr.onrender.com`) | Hero headline `THE 2025 GRID. DECODED.`, KPIs: `24` GP Races, `4` Unique Winners, `702` Stationary Pit Stops, `821` Total Pit-Lane Records | Headline `THE 2025 GRID. DECODED.` rendered cleanly with `24`, `4`, `702`, `821`; sidebar displayed `Database connected: Apexline`. | **PASS** | `01_uat01_season_dashboard.png` |
| 2 | Inspect Fastest Stationary Pit Stop & Season Spotlight | `1.800 s`, Oscar PIASTRI, McLaren, Qatar GP, pit-lane `27.853 s`; Spotlight shows driver wins leader, McLaren (`775 Pts`), fastest stop | Confirmed `1.800 s`, `Oscar PIASTRI - McLaren (Qatar Grand Prix)`, `Pit-Lane Transit: 27.853 s`, Spotlight `Max VERSTAPPEN · Lando NORRIS` (`6 Wins`), `McLaren` (`775 Pts`), fastest stop `1.800 s`. | **PASS** | `01_uat01_season_dashboard.png` |
| 3 | Expand / inspect winners cards, chart & ledger | `24` round cards + chart + expandable ledger (`Lando NORRIS`, `Oscar PIASTRI`, `Max VERSTAPPEN`, `George RUSSELL`) | All four winners confirmed across the season winners ledger and round cards after expanding the table section. | **PASS** | `01_uat01_season_dashboard.png` |
| 4 | Open **Race Explorer** -> **Round 1, Australian Grand Prix** | Melbourne, `Temporary - Street`; podium & classification led by `Lando NORRIS`, `Max VERSTAPPEN`, `George RUSSELL` | Confirmed `Australian Grand Prix` (`AUSTRALIA`, `MELBOURNE`, `TEMPORARY - STREET`), top-3 podium `P1 Lando NORRIS` (`57` laps, `25` pts), `P2 Max VERSTAPPEN` (`0.895`, `18` pts), `P3 George RUSSELL` (`8.481`, `15` pts). | **PASS** | `02_uat01_australia_race_classification.png` |
| 5 | Inspect **Pit Stops** tab (Australia) | `82` pit-lane records, `34` stationary stops, fastest `2.300 s`, drive-through note | Confirmed `82` records, `34` stationary stops, fastest `2.300 s`, and explanatory drive-through / stationary distinction note. | **PASS** | Playwright DOM log (`uat01_step5`) |
| 6 | Inspect **Tyre Strategy** tab (Australia) | Warning for `5` invalid stint records; `INTERMEDIATE`, `HARD`, `MEDIUM` legend; readable labels such as `"30L"` on green bars | Warning `"5 stint record(s) had missing or invalid lap bounds (lap_end < lap_start)..."` shown; `INTERMEDIATE`, `HARD`, `MEDIUM` legend rendered; `30L` label inspected in SVG DOM with dark fill `rgb(17, 24, 39)` (`#111827`). | **PASS** | `03_uat01_australia_tyre_strategy.png` |
| 7 | Inspect **Weather Summary** tab (Australia) | Air `15.7 °C`, track `18.9 °C` (max `19.4 °C`), humidity `78.4 %`, `Wet (Rain Observed)`, `178` samples | Confirmed `15.7 °C`, `18.9 °C`, `19.4 °C`, `78.4 %`, `Wet (Rain Observed)`, and `178` observations. | **PASS** | Playwright DOM log (`uat01_step7`) |
| 8 | Select **Round 8 — Monaco Grand Prix** | Pit tab `40` / `39` / `2.000 s`; Weather `22.2 °C`, `Dry`, `160` samples; Tyre warning `4` stints | Pit tab confirmed `40` / `39` / `2.000 s`; Tyre tab showed `4` stint warning; Weather banner showed `DRY · NO RAIN OBSERVED`, `TRACK BAND: ABOVE 40°C`, `160 TELEMETRY SAMPLES`, `22.2 °C` air (`43.3 °C` avg / `45.2 °C` max track, `52.5 %` humidity). | **PASS** | `04_uat01_monaco_weather.png` |
| 9 | Select **Round 2 — Chinese Grand Prix** | Pit tab `25` / `24` / `2.100 s`; Weather `27.2 °C`, `Dry`, `154` samples | Pit tab confirmed `25` / `24` / `2.100 s`; Weather tab confirmed `27.2 °C`, `Dry`, `154` samples. | **PASS** | Playwright DOM log (`uat01_step9`) |

---

### UAT-02: Driver Transfers & Team Comparison Analysis

| Step | Action | Expected Behavior | Actual Observed Behavior | Status | Evidence |
|---:|---|---|---|---|---|
| 1 | Open **Driver Profile** -> **Liam LAWSON (#30)** | Wins `0`, Podiums `0`, DNFs `5`, Races Entered `24`, Avg Pos `11.42`, Teams Raced For `2`, notice naming `Red Bull Racing` & `Racing Bulls` | All 8 KPI cards matched (`0`, `0`, `5`, `24`, `0`, `0`, `11.42`, `2`); official headshot loaded (`naturalWidth > 0`); transfer notice `"Mid-season team transfer recorded in 2025: Red Bull Racing, Racing Bulls"` shown. | **PASS** | `05_uat02_driver_lawson.png` |
| 2 | Read **Race-by-Race Performance** table (Lawson) | Round 1 Australian GP (`Red Bull Racing`, `DNF`, `46` laps) and Round 8 Monaco (`Racing Bulls`, `P8`, `4` pts) | Round 1 observed verbatim: `1 Australian Grand Prix Red Bull Racing DNF 46 — 0`. Round 8 observed verbatim: `8 Monaco Grand Prix Racing Bulls P8 77 +1 LAP 4`. | **PASS** | `05_uat02_driver_lawson.png` + `verify_lawson_r8.mjs` |
| 3 | Inspect finishing-position chart (Lawson) | Separate series for `Red Bull Racing` and `Racing Bulls` | Plotly legend rendered `Red Bull Racing` and `Racing Bulls` series distinctly across rounds. | **PASS** | `05_uat02_driver_lawson.png` |
| 4 | Select **Yuki TSUNODA (#22)** | DNFs `1`, Avg Pos `12.30`, Teams `2` (`Racing Bulls`, `Red Bull Racing`) | Confirmed `1` DNF, `24` races, `12.30` avg pos, `2` teams (`Racing Bulls`, `Red Bull Racing`), official headshot loaded. | **PASS** | `06_uat02_driver_tsunoda.png` |
| 5 | Open **Team Comparison** | `10` constructor banners with spectrum strip; charts; note that Sprint points are excluded | All `10` constructor banners (`McLaren 775 pts` down to `Alpine 20 pts`), charts, and explicit `"GRAND PRIX POINTS (EXCLUDES SPRINTS)"` label rendered cleanly. | **PASS** | `07_uat02_team_comparison.png` |
| 6 | Clear all teams from multiselect | `"Select at least one team above to inspect comparisons."` with no error | Clicking clear-all displayed `"Select at least one team above to inspect comparisons."` cleanly with zero stack traces or errors. | **PASS** | `08_uat02_team_empty_state.png` |

---

### UAT-03: Pit Wall Filtering, Longest Stints & Observational Context

| Step | Action | Expected Behavior | Actual Observed Behavior | Status | Evidence |
|---:|---|---|---|---|---|
| 1 | Open **Pit Wall Leaderboards** (`THE PIT WALL`, no filters) | `821` pit-lane records, `702` stationary stops, fastest `1.800 s` | KPIs displayed `821`, `702`, `1.800 s`; Rank #1 card `Oscar PIASTRI · McLaren · Qatar Grand Prix · Lap 42 · Lane 27.853 s`. | **PASS** | `09_uat03_pit_wall_default.png` |
| 2 | Filter **Race = Round 8 — Monaco Grand Prix** and **Team = McLaren** | `4` records, `4` stationary stops, fastest `2.200 s`; `Lando NORRIS` & `Oscar PIASTRI` | KPIs updated to `4`, `4`, `2.200 s`; top cards & table showed `Lando NORRIS` (`2.200 s`), `Oscar PIASTRI` (`2.300 s`), `Lando NORRIS` (`2.700 s`). | **PASS** | `10_uat03_pit_wall_monaco_mclaren.png` |
| 3 | Reset filters (`All Races`, `All Teams`), open **Longest Valid Stints** | Stint length chart (`Laps`) and table by driver & compound | Chart + readable formatted table rendered cleanly across compounds. | **PASS** | Playwright DOM log (`uat03_step3`) |
| 4 | Open **Pit Stops by Race** | Chronological race bars from `Australian Grand Prix` to `Abu Dhabi Grand Prix` | Both `Australian` and `Abu Dhabi` race bars/entries confirmed in tab panel. | **PASS** | Playwright DOM log (`uat03_step4`) |
| 5 | Open **Strategy & Weather Context** | Observational non-causal statement; `Q21` (`31`/`232`/`181`/`35`), `Q25` (`6`/`266` wet vs `18`/`555` dry), `Q26` (`8` races per temp band) | Confirmed caveat `"All tables include exact sample counts and do not imply causal performance effects"`, `Q21` (`31`, `232`, `181`, `35`), `Q25` (`Wet: 6 races, 266 records, 160 stationary` vs `Dry: 18 races, 555 records, 542 stationary`), and `Q26` (`Below 30°C: 8`, `30-40°C: 8`, `Above 40°C: 8`). | **PASS** | `11_uat03_pit_wall_strategy_weather.png` + DOM dump |
| 6 | Verify stationary vs pit-lane wording | Stationary box time and pit-lane transit time kept distinct | Confirmed separate labels (`Stationary Stop (s)` / `Stationary Stops` vs `Pit Lane (s)` / `Pit-Lane Records`) plus methodology footer. | **PASS** | `09`–`11` PNGs |

---

### UAT-04: First-Time User Clarity, Cache Refresh, Fallback & Safe Disposable DB Outage

| Step | Action | Expected Behavior | Actual Observed Behavior | Status | Evidence |
|---:|---|---|---|---|---|
| 1 | Inspect sidebar navigation across all 5 pages | All 5 pages reachable with clear titles and one-line descriptions | Confirmed all 5 sidebar links (`Season Dashboard`, `Race Explorer`, `Driver Profile`, `Team Comparison`, `Pit Wall Leaderboards`) navigated cleanly with descriptive subtitles. | **PASS** | `01`, `02`, `05`, `07`, `09` PNGs |
| 2 | Verify units and metric labels | `(s)`, `(L)`, `(°C)`, `(%)` shown cleanly | Confirmed `s` (pit times), `L` (stint laps), `°C` (air/track temps), and `%` (humidity) displayed across dashboards & tables. | **PASS** | `01`, `03`, `04`, `09` PNGs |
| 3 | Trigger zero-results empty state | Clear empty-state prompt, no exception | Team Comparison clear-all displayed `"Select at least one team above to inspect comparisons."` without error. | **PASS** | `08_uat02_team_empty_state.png` |
| 4 | Click **Refresh Cached Data** in sidebar | Page reloads cleanly with matching KPIs (`24`, `4`, `702`, `821`) | Page reloaded with identical metrics (`24`, `4`, `702`, `821`) and healthy `Database connected: Apexline`. | **PASS** | `12b_uat04_after_cache_refresh.png` |
| 5 | Stop disposable PG16 (`apexline-postgres-final-qa`, port `5543`) and load Streamlit (`8622`) | Friendly `"Unable to load Season Dashboard from PostgreSQL..."` message, sidebar unavailable, **zero credentials leaked** | Rendered friendly error banner `"Unable to load Season Dashboard from PostgreSQL. Verify that the apexline-postgres container is running and .env is configured."` and sidebar `"Database unavailable. Check apexline-postgres and .env."`. Confirmed zero password, DSN, or port `5543` leakage in page text. *(Hosted Neon & live Render untouched.)* | **PASS (Disposable PG16)** | `13_uat04_disposable_db_outage.png` |
| 6 | Restart disposable PG16 (`apexline-postgres-final-qa`) and trigger **Refresh Cached Data** | App recovers cleanly to full `THE 2025 GRID. DECODED.` view (`24` / `821`) | App recovered immediately upon refresh, restoring `Database connected: apexline` and full Season Dashboard KPIs (`24`, `4`, `702`, `821`), after which `apexline-postgres-final-qa` and `apexline_pgdata_final_qa` were cleanly removed. | **PASS (Disposable PG16)** | `14_uat04_disposable_db_recovery.png` |
| 7 | Confirm `DEF-006` / `DEF-008` / `DEF-009` hold cleanly | Readable Pit Wall headers (`DEF-008`), `<3L` labels suppressed (`DEF-009`), `#43` SVG initials badge fallback (`DEF-006`) | All three verified on live Render (`11_uat03_pit_wall_strategy_weather.png`, `03_uat01_australia_tyre_strategy.png`, and `#43 Franco COLAPINTO` displaying `COL #43` SVG badge with `"Official headshot unavailable; showing driver badge."`). | **PASS** | `12_uat04_colapinto_svg_fallback.png` |

---

## 4. Observations, Defects & Recommendations

1. **Footer Version String Pending Render Redeploy (Minor / Cosmetic — Fixed in Repo `9d0040e`):** Live captures on `https://apexline-zjlr.onrender.com` taken during this simulated UAT still showed `"served from PostgreSQL 16"` in `render_methodology_footer()` (`08_uat02_team_empty_state.png`) because Render was serving commit `d013027`. Repo commit `9d0040e` already updated `app/components/ui_helpers.py` to `"served from PostgreSQL"`, which takes effect as soon as Render deploys the merged `main` branch.
2. **Pre-existing UI Consistency Note (`DEF-001`–`DEF-012`):** Zero new functional, contrast, broken-image, or calculation defects surfaced during the live simulated walkthrough (`0` console errors).

---

## 5. Limitations & Remaining Human Acceptance Work

- **Not Independent Human UAT:** Every scenario step above was executed programmatically via Playwright under the supervision of an AI assistant. Subjectivity checks (first-time comprehension, visual comfort for non-authors, real-world usability pacing) still require human evaluation.
- **Disposable Outage Environment:** Steps `UAT-04.5` and `UAT-04.6` intentionally ran against isolated local Docker PostgreSQL 16 (`apexline-postgres-final-qa`, port `5543`) rather than disrupting hosted Neon PostgreSQL 18.7 (`Apexline`) or the live Render deployment, consistent with regression evidence in [`tests/regression/test_p5_resilience.py`](../../tests/regression/test_p5_resilience.py), [`assets/screenshots/redesign-qa/11_desktop_db_error_state.png`](../../assets/screenshots/redesign-qa/11_desktop_db_error_state.png), and [`docs/qa/E2E_AND_UAT_REPORT.md`](E2E_AND_UAT_REPORT.md).
- **Subsequent Closeout Completion (`2026-12-13`):** While this pre-merge simulated walkthrough itself is automated evidence, project owner **Devansh Sharma** subsequently completed human UAT (`28/28 PASS`) in [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md) and formally approved **Gate `G5`** on `2026-12-13` (superseding the pre-closeout pending status).
