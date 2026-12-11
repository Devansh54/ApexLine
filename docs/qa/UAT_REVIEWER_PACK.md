# ApexLine: Human UAT Reviewer Pack (UAT-01 to UAT-04)

**Status: AWAITING HUMAN REVIEWERS.** No human has run these scenarios yet. An AI-assistant walkthrough exists (E2E report section 8.5) but does **not** count as human UAT.

**Prepared for:** Harsh (to coordinate), Devansh (final review)
**Application:** ApexLine — 2025 F1 Pit Wall Control Room (5 Streamlit pages, `d013027` redesigned UI)
**Target URLs:** Public Render service `https://apexline-zj1r.onrender.com` *(verify it is live and serving `d013027` / `"THE 2025 GRID. DECODED."` before sharing with reviewers)*, or local `http://localhost:8501`
**Time:** about 15 minutes per scenario

## 1. Who should review
| Scenario | Persona | Suggested reviewer |
|---|---|---|
| UAT-01 | F1 enthusiast | Someone who follows Formula 1 |
| UAT-02, UAT-03 | Motorsport data analyst | Someone comfortable with tables and charts (a teammate other than the author of the page, if possible) |
| UAT-04 | General user | Someone who has not seen the app before |

Use at least one reviewer who did not build the application. A reviewer may cover several scenarios.

## 2. Before the session (facilitator: Harsh / Devansh)
1. Confirm whether reviewers are using the public Render deployment (`https://apexline-zj1r.onrender.com`, backed by hosted Neon PostgreSQL 18.7 read-only `apexline_app`) or a local session (`python -m streamlit run app/main.py`, `http://localhost:8501`). If using Render Free tier, allow ~30–60 s on initial cold start.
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

## 4. Recording table (one per reviewer)
**Reviewer name:** ____________________  **Role / persona:** ____________________  **Date:** ____________
**Scenarios covered:** ☐ UAT-01  ☐ UAT-02  ☐ UAT-03  ☐ UAT-04  **Browser / device:** ____________________

| Scenario | Steps passed / total | Result (PASS / FAIL / PASS WITH NOTES) | What you saw that differed | Evidence (screenshot name, if any) |
|---|---|---|---|---|
| UAT-01 | ___ / 9 | | | |
| UAT-02 | ___ / 6 | | | |
| UAT-03 | ___ / 6 | | | |
| UAT-04 | ___ / 7 | | | |

**Overall:** ☐ I accept the application for the scenarios I covered  ☐ I accept with the notes above  ☐ I do not accept (reasons below)
**Comments and suggestions:**

**Signature (typed name is fine):** ____________________

## 5. After the session (Harsh)
1. Copy each reviewer's results into `docs/qa/E2E_AND_UAT_REPORT.md` section 7.3 (reviewer, date, result, observations, evidence).
2. Log every FAIL or confusing item in `docs/qa/DEFECT_LOG.md` with severity and steps to reproduce.
3. Update `docs/qa/RELEASE_CHECKLIST.md` row 4 and the tracker only after real sign-offs are recorded. State clearly if any scenario has no human reviewer yet.
4. Send the filled recording tables to Devansh.

## 6. Handover Messages
**Internal handover (for Devansh & Harsh):**
> ApexLine engineering, disposable PostgreSQL 16 verification (`78/78` pytest, `16/16` DB verifier, `0` CVEs on Python 3.12, `0` High Bandit findings), and local responsive/accessibility Playwright QA (`1440×900`, `768×1024`, `390×844`, `axe-core`) are complete on `devansh-final-verification` (`d013027`). Before collecting human UAT sign-offs, verify on the Render dashboard that `ApexLine` (`https://apexline-zj1r.onrender.com`) has deployed `d013027` (`Live`) against the read-only Neon `apexline_app` role (`404 no-server` was observed prior to dashboard confirmation), then coordinate UAT-01 through UAT-04 using the recording table in Section 4.

**Message to send to reviewers (copy and edit):**
> Hi <name>, I need about 15 minutes of your time to test ApexLine, our 2025 Formula 1 Pit Wall Analytics app, as part of final release acceptance. I will share the link (`https://apexline-zj1r.onrender.com` or local session) and a short checklist with expected numbers. Please tell me honestly if anything is unclear, slow, or looks wrong, and return the short sign-off form in Section 4. Thank you!
> When: <date and time>  Where: <link or room>
