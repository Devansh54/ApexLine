# ApexLine — Post-Merge AI-Assisted Simulated User Acceptance Walkthrough

**Testing Agent:** AI-assisted automated browser walkthrough (Playwright)  
**Target Live URL (`main`):** `https://apexline-zjlr.onrender.com`  
**Production Deployment Basis:** Configured Render branch `main` (confirmed by the project owner; authenticated Render dashboard UI/CLI was not accessible from this workspace to query the deployment SHA directly). Post-merge runtime matches merged PR #5 changes (`bda5c8c` / `9d0040e`), evidenced directly in the live DOM by the updated methodology footer displaying `"served from PostgreSQL"` without the earlier hardcoded `"PostgreSQL 16"`.  
**Production Database:** Hosted Neon PostgreSQL 18.7 (`ApexLine`, branch `production`, database `Apexline`, runtime role `apexline_app`)  
**Disposable Outage Target (`UAT-04` Steps 5–6):** Isolated local Docker PostgreSQL 16 (`apexline-postgres-final-qa`, `127.0.0.1:5543`, volume `apexline_pgdata_final_qa`) paired with local Streamlit (`127.0.0.1:8622`)  
**Walkthrough Date:** `2026-12-13` (`05:30Z`–`05:37Z` UTC / `11:00`–`11:07` IST)  
**Browser & Viewports:** Playwright headless Google Chrome on Windows 11 across Desktop (`1440×900`), Tablet (`768×1024`), and Mobile (`390×844`)  
**Previous Pre-Merge Baseline Preserved:** [`docs/qa/SIMULATED_UAT_REPORT.md`](SIMULATED_UAT_REPORT.md) (`assets/screenshots/simulated-uat/`)

---

## 1. Purpose & Integrity Statement

This report documents a **fresh post-merge simulated UAT and responsive visual pass** run directly against the live Render deployment after PR #5 (`bda5c8c`) merged into `main` and Render switched to `main`.

> **Explicit Integrity Statement:**  
> This walkthrough is **AI-assisted automated browser testing (Playwright)**—it is **not** independent human user acceptance testing. No fictional human reviewers, personas, signatures, or human review dates are recorded. *(Historical post-merge note prior to final closeout: project-owner human UAT `28/28 PASS` and Gate `G5` approval were subsequently recorded by **Devansh Sharma** on `2026-12-13` in [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md) and [`PROJECT_PHASE_TRACKER.md`](../team_execution/PROJECT_PHASE_TRACKER.md).)*

---

## 2. Live Deployment & Responsive Verification Summary

- **Render Health Endpoint:** `https://apexline-zjlr.onrender.com/_stcore/health` returned `HTTP/1.1 200 OK`, body `ok`.
- **Merged `main` Build Confirmation in Live DOM:** The methodology footer on live Render now reads `"Historical 2025 Formula 1 Grand Prix season data sourced from the unofficial OpenF1 API and served from PostgreSQL (Sprint sessions excluded from GP race classifications)"` (`08_uat02_team_empty_state.png`), confirming the merged `9d0040e` → `bda5c8c` build is active rather than the earlier `d013027` (`PostgreSQL 16`) build.
- **Database Status:** Sidebar displayed `Database connected: Apexline`.
- **Console / Page Errors:** `0` browser `console.error` messages and `0` uncaught `pageerror` exceptions across all desktop, tablet, and mobile flows (`consoleErrors: []`, `pageErrors: []`).

| Viewport | Page(s) Verified | `scrollWidth` / `innerWidth` | Horizontal Overflow | Broken Images | Evidence |
|---|---|---:|---:|---:|---|
| Desktop (`1440×900`) | All 5 pages + interactive tabs/filters | `1440 / 1440` | `0 px` | `0` | `01`–`12b` in `assets/screenshots/post-merge-uat/` |
| Tablet (`768×1024`) | Season Dashboard | `768 / 768` | `0 px` | `0` | `15_tablet_season_dashboard.png` |
| Mobile (`390×844`) | Season Dashboard, Driver Profile, Pit Wall Leaderboards | `390 / 390` (all 3 pages) | `0 px` | `0` | `16_mobile_season_dashboard.png`, `17_mobile_driver_profile.png`, `18_mobile_pit_wall.png` (`17`/`18` confirm accessible mobile navigation drawer) |

---

## 3. Scenario Summary (`28 / 28` Simulated Steps)

| Scenario | Focus | Environment | Steps Passed / Total | Status | Screenshots (`assets/screenshots/post-merge-uat/`) |
|---|---|---|---:|---|---|
| **UAT-01** | F1 enthusiast (Season Dashboard & 3 Grand Prix races) | Live Render (`main`) | `9 / 9` | **PASS (Simulated)** | `01`, `02`, `03`, `04` |
| **UAT-02** | Driver transfers (`#30`, `#22`) & Team Comparison | Live Render (`main`) | `6 / 6` | **PASS (Simulated)** | `05`, `06`, `07`, `08` |
| **UAT-03** | Pit Wall filtering, longest stints & Strategy/Weather Context | Live Render (`main`) | `6 / 6` | **PASS (Simulated)** | `09`, `10`, `11` |
| **UAT-04** | Navigation clarity, units, refresh, SVG fallback & safe outage/recovery | Steps 1–4, 7 on Live Render; Steps 5–6 on Disposable PG16 (`5543`) | `7 / 7` | **PASS (Simulated)** | `12`, `12b`, `13`, `14` |

---

## 4. Scenario-by-Scenario Walkthrough Observations

### UAT-01: F1 Enthusiast Explores Season Dashboard & Three Races (`9 / 9` PASS)

| Step | Expected | Observed on Post-Merge Render (`main`) | Status | Evidence |
|---:|---|---|---|---|
| 1 | Season Dashboard headline & KPIs (`24`, `4`, `702`, `821`) | Hero headline `THE 2025 GRID. DECODED.`; sidebar `Database connected: Apexline`; KPIs `24`, `4`, `702`, `821`. | **PASS** | `01_uat01_season_dashboard.png` |
| 2 | Fastest stationary pit stop & Season Spotlight | `1.800 s`, `Oscar PIASTRI - McLaren (Qatar Grand Prix)`, `Pit-Lane Transit: 27.853 s`; Spotlight `Max VERSTAPPEN · Lando NORRIS` (`6 Wins`), `McLaren` (`775 Pts`), `1.800 s`. | **PASS** | `01_uat01_season_dashboard.png` |
| 3 | Season winners cards, chart & ledger | All `24` GP round cards (`R01 AUSTRALIA`..`R24 UNITED ARAB EMIRATES`), winners chart, and expandable ledger verified for `Lando NORRIS`, `Oscar PIASTRI`, `Max VERSTAPPEN`, `George RUSSELL`. | **PASS** | `01_uat01_season_dashboard.png` |
| 4 | Race Explorer -> Round 1 Australian GP | Banner `Australian Grand Prix` (`AUSTRALIA`, `MELBOURNE`, `TEMPORARY - STREET`); classification podium led by `Lando NORRIS`, `Max VERSTAPPEN`, `George RUSSELL`. | **PASS** | `02_uat01_australia_race_classification.png` |
| 5 | Australia GP Pit Stops tab | `82` pit-lane records, `34` stationary stops, `2.300 s` fastest stop, drive-through distinction note visible. | **PASS** | Playwright DOM dump (`uat01_step5`) |
| 6 | Australia GP Tyre Strategy tab | Warning for `5` invalid stint records; `INTERMEDIATE`, `HARD`, `MEDIUM` legend; `"30L"` label verified in SVG DOM with dark fill `rgb(17, 24, 39)` (`#111827`). | **PASS** | `03_uat01_australia_tyre_strategy.png` |
| 7 | Australia GP Weather Summary tab | Air `15.7 °C`, track `18.9 °C` (max `19.4 °C`), humidity `78.4 %`, `Wet (Rain Observed)`, `178` samples. | **PASS** | Playwright DOM dump (`uat01_step7`) |
| 8 | Monaco GP Pit Stops, Tyre Strategy & Weather | Pit tab `40` / `39` / `2.000 s`; Tyre tab `4` invalid stints warning; Weather `22.2 °C`, `Dry`, `160` samples. | **PASS** | `04_uat01_monaco_weather.png` |
| 9 | Chinese GP Pit Stops & Weather | Pit tab `25` / `24` / `2.100 s`; Weather `27.2 °C`, `Dry`, `154` samples. | **PASS** | Playwright DOM dump (`uat01_step9`) |

### UAT-02: Driver Profile & Team Comparison Analysis (`6 / 6` PASS)

| Step | Expected | Observed on Post-Merge Render (`main`) | Status | Evidence |
|---:|---|---|---|---|
| 1 | Liam Lawson (#30) KPIs & headshot | `0` wins, `0` podiums, `5` DNFs, `24` races, `11.42` avg classified position, `2` teams (`Red Bull Racing, Racing Bulls`), official headshot loaded (`brokenImages: 0`). | **PASS** | `05_uat02_driver_lawson.png` |
| 2 | Lawson Round 1 Australian GP row | Exact HTML table row observed: `1 Australian Grand Prix Red Bull Racing DNF 46 — 0`. | **PASS** | `05_uat02_driver_lawson.png` + DOM table |
| 3 | Lawson Round 8 Monaco transfer & position chart | Exact HTML table row observed: `8 Monaco Grand Prix Racing Bulls P8 77 +1 LAP 4`; chart legend separated `Red Bull Racing` & `Racing Bulls` traces. | **PASS** | `05_uat02_driver_lawson.png` + DOM table |
| 4 | Yuki Tsunoda (#22) profile & transfer | Confirmed `1` DNF, `24` races, `12.30` avg pos, transfer notice `Racing Bulls, Red Bull Racing`, official headshot loaded. | **PASS** | `06_uat02_driver_tsunoda.png` |
| 5 | Ten constructor banners, charts & Sprint exclusion note | All `10` constructor banners (`McLaren 775`..`Alpine 20`), points/podium/top-10 charts, and explicit `"GRAND PRIX POINTS (EXCLUDES SPRINTS)"` label confirmed. | **PASS** | `07_uat02_team_comparison.png` |
| 6 | Team Comparison clear-all empty state | Clearing multiselect displayed `"Select at least one team above to inspect comparisons."` without errors; footer confirmed `"served from PostgreSQL"`. | **PASS** | `08_uat02_team_empty_state.png` |

### UAT-03: Pit Wall Filtering, Longest Stints & Observational Context (`6 / 6` PASS)

| Step | Expected | Observed on Post-Merge Render (`main`) | Status | Evidence |
|---:|---|---|---|---|
| 1 | Default leaderboard KPIs (`821`, `702`, `1.800 s`) | Displayed `821`, `702`, `1.800 s` cleanly. | **PASS** | `09_uat03_pit_wall_default.png` |
| 2 | Monaco GP + McLaren filtering | Narrowed to `4` records, `4` stationary stops, `2.200 s` fastest stop (`Lando NORRIS`, `Oscar PIASTRI`). | **PASS** | `10_uat03_pit_wall_monaco_mclaren.png` |
| 3 | Longest Valid Stints chart & table | Resetting filters to `All Races` / `All Teams` rendered the Plotly chart & `Laps` table cleanly. | **PASS** | Playwright DOM dump (`uat03_step3`) |
| 4 | Pit Stops by Race chronology | Verified chronological span from `Australian` to `Abu Dhabi`. | **PASS** | Playwright DOM dump (`uat03_step4`) |
| 5 | Strategy & Weather Context sample counts & caveat | Confirmed caveat `"All tables include exact sample counts and do not imply causal performance effects"`, `Q21` (`0-stop 31`, `1-stop 232`, `2-stop 181`, `3+-stop 35`), `Q25` (`Wet 6/266`, `Dry 18/555`), `Q26` (`Below 30°C: 8`, `30-40°C: 8`, `Above 40°C: 8`). | **PASS** | `11_uat03_pit_wall_strategy_weather.png` + DOM table |
| 6 | Separation of stationary box time vs pit-lane transit | Separate headers and methodology text verified (`Stationary box time` vs `pit-lane transit`). | **PASS** | `09`–`11` PNGs |

### UAT-04: Navigation Clarity, Units, Refresh, Fallback & Safe Disposable Outage (`7 / 7` PASS)

| Step | Expected | Observed Result | Status | Evidence |
|---:|---|---|---|---|
| 1 | Sidebar navigation across all 5 pages | All 5 pages (`Season Dashboard`, `Race Explorer`, `Driver Profile`, `Team Comparison`, `Pit Wall Leaderboards`) navigated cleanly with clear titles/subtitles. | **PASS** | `01`–`09` PNGs |
| 2 | Units & labels (`s`, `L`, `°C`, `%`) | Confirmed metric units (`s`, `Laps`, `°C`, `%`) visible across relevant cards/axes/tables. | **PASS** | `01`, `03`, `04`, `09` PNGs |
| 3 | Empty-state prompt | Team Comparison clear-all displayed clear prompt with `0` errors. | **PASS** | `08_uat02_team_empty_state.png` |
| 4 | Refresh Cached Data | Sidebar button reloaded Season Dashboard with identical KPIs (`24`, `4`, `702`, `821`, `1.800 s`). | **PASS** | `12b_uat04_after_cache_refresh.png` |
| 5 | Database outage handling (Disposable PG16 `5543`) | With isolated `apexline-postgres-final-qa` stopped, local Streamlit (`8622`) showed `"Unable to load Season Dashboard from PostgreSQL. Verify that the apexline-postgres container is running and .env is configured."` & sidebar `"Database unavailable..."`, with `secretLeaked: false`. *(Neon & live Render untouched.)* | **PASS (Disposable PG16)** | `13_uat04_disposable_db_outage.png` |
| 6 | Database recovery after restart & refresh | Restarting `apexline-postgres-final-qa` + `Refresh Cached Data` immediately restored `Database connected: apexline` and all Season KPIs (`24`, `821`), after which `apexline-postgres-final-qa` and `apexline_pgdata_final_qa` were removed (`docker ps -a` / `docker volume ls` verified real resources intact). | **PASS (Disposable PG16)** | `14_uat04_disposable_db_recovery.png` |
| 7 | Driver SVG fallback & UI fixes (`DEF-006`/`008`/`009`) | `#43 Franco COLAPINTO` rendered `COL #43` SVG badge with `"Official headshot unavailable; showing driver badge."`; `DEF-008` Pit Wall headers and `DEF-009` `<3L` label hiding held cleanly on live `main`. | **PASS** | `12_uat04_colapinto_svg_fallback.png` |

---

## 5. Defects & Remaining Acceptance Requirements

- **New Defects Discovered Post-Merge:** None (`0` console errors, `0` page errors, `0` broken images, `0 px` horizontal overflow).
- **Render Dashboard Verification Limitation:** Authenticated Render dashboard UI/CLI was not accessible from this workspace (`render` CLI absent; browser session unauthenticated). Live runtime behavior on `https://apexline-zjlr.onrender.com` was independently confirmed via `/_stcore/health` (`HTTP 200 ok`) and the updated post-`9d0040e` methodology footer (`served from PostgreSQL`) rendered by the merged `main` build.
- **Formal Acceptance Status (Final Closeout `2026-12-13`):**
  - **Human UAT (`UAT-01`–`UAT-04`):** Completed by project owner **Devansh Sharma** (`28/28 PASS`, `2026-12-13` attestation, zero issues reported; see [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md)).
  - **Gate `G5` & Phase `P5`:** **Gate `G5` APPROVED** by Devansh Sharma and **Phase `P5` COMPLETED** (`2026-12-13`).
