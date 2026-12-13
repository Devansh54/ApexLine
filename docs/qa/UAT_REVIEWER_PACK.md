# ApexLine: Human UAT Reviewer Pack (UAT-01 to UAT-04)

**Status: COMPLETE — PROJECT-OWNER HUMAN UAT PASSED**  
*(Project-owner acceptance completed on `2026-12-13` by Devansh Sharma. Supporting automated Playwright walkthroughs exist separately in [`docs/qa/SIMULATED_UAT_REPORT.md`](SIMULATED_UAT_REPORT.md) and [`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`](POST_MERGE_SIMULATED_UAT_REPORT.md).)*

**Prepared by / Facilitator:** Harsh (P5 QA & Release Lead)  
**Reviewer / Human UAT Tester:** Devansh Sharma (Project Owner)  
**Attestation Date:** `2026-12-13` *(date of project-owner closeout attestation; per-scenario timestamps and exact browser/device metadata were not separately captured)*  
**Application:** ApexLine — 2025 F1 Pit Wall Control Room (5 Streamlit pages, `main` post-PR #5 `bda5c8c` / PR #6 `fbaf631`)  
**Target Application:** `https://apexline-zjlr.onrender.com`  
**Scenarios Covered:** `UAT-01`, `UAT-02`, `UAT-03`, `UAT-04`
**Time:** about 15 minutes per scenario

## 1. Who should review
| Scenario | Persona | Suggested reviewer |
|---|---|---|
| UAT-01 | F1 enthusiast | Someone who follows Formula 1 |
| UAT-02, UAT-03 | Motorsport data analyst | Someone comfortable with tables and charts (a teammate other than the author of the page, if possible) |
| UAT-04 | General user | Someone who has not seen the app before |

Use at least one reviewer who did not build the application. A reviewer may cover several scenarios.

## 2. Before the session (facilitator: Harsh / Devansh)
1. Confirm whether reviewers are using the public Render deployment (`https://apexline-zjlr.onrender.com`, backed by hosted Neon PostgreSQL 18.7 read-only `apexline_app`) or a local session (`python -m streamlit run app/main.py`, `http://localhost:8501`). If using Render Free tier, allow ~30–60 s on initial cold start.
2. Do not coach the reviewer. Answer only access problems.
3. Give each reviewer this pack and the recording table (section 4).
4. Keep automated QA captures (`assets/screenshots/redesign-qa/` and `assets/screenshots/populated/`) for engineering reference only; AI browser runs do not substitute for human sign-off.

## 3. Scenarios
Mark each step PASS, FAIL or UNCLEAR. If the screen differs from "Expected", write what you saw.

### UAT-01: F1 enthusiast explores the season and three races
| # | Step | Expected |
|---|---|---|
| 1 | Open **Season Dashboard** | Hero headline **THE 2025 GRID. DECODED.**; KPI cards: **24** Grand Prix Races, **4** Unique Winners, **702** Stationary Pit Stops, **821** Total Pit-Lane Records |
| 2 | Read "Fastest Stationary Pit Stop" & "Season Spotlight" | **1.800 s**, Oscar PIASTRI, McLaren, Qatar Grand Prix; pit-lane transit **27.853 s** shown separately; Spotlight shows driver wins leader portrait, McLaren (`775 Pts`), and fastest stop |
| 3 | Look at the winners cards, chart, and table | 24 round cards + chart + expandable ledger; winners include Lando NORRIS, Oscar PIASTRI, Max VERSTAPPEN, George RUSSELL |
| 4 | Open **Race Explorer**, pick **Round 1, Australian Grand Prix** | Race Control banner + Melbourne, Temporary - Street. Top-3 Podium cards & classification start Lando NORRIS, Max VERSTAPPEN, George RUSSELL (note: check both podium order and full classification) |
| 5 | **Pit Stops** tab | **82** pit-lane records, **34** stationary stops, fastest **2.300 s**; note about drive-through records without a box time |
| 6 | **Tyre Strategy** tab | Warning that **5** stint records with invalid lap bounds are excluded; coloured bars per driver with INTERMEDIATE, HARD and MEDIUM in the legend; lap labels such as "30L" **readable on the green bars** |
| 7 | **Weather Summary** tab | Air **15.7 °C**, track **18.9 °C** (max **19.4 °C**), humidity **78.4 %**, **Wet (Rain Observed)**, **178** observations |
| 8 | Pick **Monaco Grand Prix** (Round 8) | Pit tab **40** records / **39** stationary / **2.000 s**; weather **22.2 °C**, **Dry**, **160** observations; tyre warning for **4** stints |
| 9 | Pick **Chinese Grand Prix** (Round 2) | Pit tab **25** records / **24** stationary / **2.100 s**; weather **27.2 °C**, **Dry**, **154** observations |

Question: could you answer "who won, how did they pit, what was the weather" for each race without help?

### UAT-02: data analyst checks a driver and team comparison
| # | Step | Expected |
|---|---|---|
| 1 | Open **Driver Profile**, choose **Liam LAWSON (#30)** | Wins 0, Podiums 0, DNFs **5**, Races Entered **24**, Avg Classified Position **11.42**, Teams Raced For **2**; notice naming **Red Bull Racing** and **Racing Bulls** |
| 2 | Read the race-by-race table | Round 1 Australian GP: Red Bull Racing, DNF, 46 laps. Round 8 Monaco: Racing Bulls, P8, 4 points |
| 3 | Look at the finishing-position chart | Two team series (Red Bull Racing, Racing Bulls) |
| 4 | Choose **Yuki TSUNODA (#22)** | DNFs **1**, Avg Classified Position **12.30**, Teams Raced For **2** (Racing Bulls, then Red Bull Racing) |
| 5 | Open **Team Comparison** | **10** constructor banners with colour spectrum strip; charts for podiums, top-10 finishes and Grand Prix points; note that sprint points are excluded |
| 6 | Remove every team from the selection | Message: "Select at least one team above to inspect comparisons." and no error |

Question: are the transfer and the points rules explained clearly enough to trust the numbers?

### UAT-03: data analyst filters the Pit Wall and reads the context tables
| # | Step | Expected |
|---|---|---|
| 1 | Open **Pit Wall Leaderboards** (`THE PIT WALL`, no filters) | **821** pit-lane records, **702** stationary stops, fastest **1.800 s** |
| 2 | Set **Race = Monaco Grand Prix** and **Team = McLaren** | **4** records, **4** stationary stops, fastest **2.200 s**; leaderboard shows Oscar PIASTRI and Lando NORRIS |
| 3 | Clear the filters; open **Longest Valid Stints** | A bar chart of stint lengths in laps by driver and compound |
| 4 | Open **Pit Stops by Race** | One bar per Grand Prix, from Australian to Abu Dhabi |
| 5 | Open **Strategy & Weather Context** | A statement that the comparisons are observational and not causal. Tables with sample sizes: stop-count groups (0-stop 31 entries, 1-stop 232, 2-stop 181, 3+-stop 35); wet **6** races / **266** pit records vs dry **18** / **555**; temperature bands each covering **8** races |
| 6 | Compare box time and pit-lane time wording | Stationary box time and pit-lane transit time are named separately and not mixed |

Question: would you be comfortable quoting these tables, given the caveats shown?

### UAT-04: first-time user checks clarity and error handling
| # | Step | Expected |
|---|---|---|
| 1 | Without instructions, find each of the five pages from the sidebar | All five reachable; page titles and one-line descriptions make sense |
| 2 | Look for units and labels | Seconds (s), laps (L), degrees Celsius (°C) and percent (%) are shown where relevant |
| 3 | Use any filter to get "no results" (for example, remove all teams on Team Comparison) | A clear message, no error text or blank screen |
| 4 | Use **Refresh Cached Data** in the sidebar | Page reloads with the same numbers |
| 5 | Facilitator stops the database, then you reload a page | A friendly "Unable to load ... from PostgreSQL" message. **No password, user or connection string is visible.** Sidebar says the database is unavailable |
| 6 | Facilitator restarts the database; refresh | The app recovers |
| 7 | Note anything confusing | Confirm that previously logged UI fixes hold cleanly: readable table headings on Pit Wall tabs (`DEF-008`), tiny 1–2 lap tyre stint bar text hidden with full details in hover (`DEF-009`), and driver headshot or SVG initials badge fallback (`DEF-006`). Report any remaining clarity issues honestly |

Question: what was the first thing you did not understand?

## 4. Completed Project-Owner Human UAT Record (`2026-12-13`)

**Reviewer:** Devansh Sharma  
**Role:** Project Owner and Human UAT Tester  
**Attestation date:** `2026-12-13` *(exact browser/device and per-scenario execution timestamps were not separately captured)*  
**Application:** ApexLine — 2025 F1 Pit Wall Control Room  
**Target application:** `https://apexline-zjlr.onrender.com`  
**Scenarios covered:** `UAT-01`, `UAT-02`, `UAT-03`, `UAT-04`

| Scenario | Passed | Result |
|---|---:|---|
| UAT-01: F1 enthusiast explores season and races | 9/9 | **PASS** |
| UAT-02: Driver and team comparison | 6/6 | **PASS** |
| UAT-03: Pit Wall and strategy analysis | 6/6 | **PASS** |
| UAT-04: First-time user and error handling | 7/7 | **PASS** |
| **Overall** | **28/28** | **PASS** |

### Owner Observations & Attestation
- The project owner confirms all four walkthroughs were personally completed and worked satisfactorily.
- No defects or acceptance-blocking issues were reported.
- **Approval / Attestation:** Project owner **Devansh Sharma** accepts the application for all tested scenarios (`UAT-01`–`UAT-04`, `28/28 PASS`) and approves **Gate G5** and final project release on **`2026-12-13`**.

### Evidence & Distinction Note
- **Owner-Attested Human UAT vs. Supporting Automated Evidence:** The `28/28 PASS` result above reflects Devansh Sharma's project-owner human UAT attestation (`2026-12-13`). Separate human-captured screenshots were not supplied.
- **Supporting Automated Evidence Only:** Post-merge Playwright automated verification and `19` desktop/tablet/mobile/outage PNG captures are archived separately in [`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`](POST_MERGE_SIMULATED_UAT_REPORT.md) and [`assets/screenshots/post-merge-uat/`](../../assets/screenshots/post-merge-uat/) *(AI-assisted automated captures, not human-captured evidence)*.

## 5. Archived Closeout Procedure & Optional Future Reviewer Template
1. Results recorded in [`docs/qa/E2E_AND_UAT_REPORT.md`](E2E_AND_UAT_REPORT.md) Sections 3, 7.3, and 14, [`docs/qa/RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md), [`docs/qa/FINAL_ACCEPTANCE_REPORT.md`](FINAL_ACCEPTANCE_REPORT.md), [`docs/qa/P5_FINAL_HANDOVER_REPORT.md`](P5_FINAL_HANDOVER_REPORT.md), and [`docs/team_execution/PROJECT_PHASE_TRACKER.md`](../team_execution/PROJECT_PHASE_TRACKER.md).
2. `0` acceptance-blocking defects reported; [`docs/qa/DEFECT_LOG.md`](DEFECT_LOG.md) closed with `0` open defects.

> **Optional Future-Use Invitation Template (Archived — Not an Outstanding Action):**  
> Hi `<name>`, I need about 15 minutes of your time to test ApexLine, our 2025 Formula 1 Pit Wall Analytics app (`https://apexline-zjlr.onrender.com`). Please follow the UAT-01 to UAT-04 steps in Section 3 and share any feedback. Thank you!
