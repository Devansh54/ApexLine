# ApexLine: P5 Final Handover & Project Closure Report

**QA owner:** Harsh  **Approver:** Devansh Sharma  **Date:** 2026-12-13 (final project closeout)  
**P5 status:** **`COMPLETED`** | **Gate `G5`:** **`APPROVED`** (`2026-12-13`) | **Human UAT:** **`COMPLETE — 28/28 PASS`** | **Final Release:** **`APPROVED`**

## How to read the evidence
| Class | Meaning |
|---|---|
| **A. Native (Linux QA)** | Verified by Harsh's QA run on Linux with **native PostgreSQL 16** (not Docker) |
| **B. Earlier Windows Run** | Initial 2026-12-08 Windows verification before PR #4 (`57/57` pytest) |
| **C. Docker Fresh Clone (Windows)** | Verified 2026-12-10 on Windows 11 Docker Desktop: final clean-commit acceptance on **`efc7957`** (`apexline-postgres-final-qa`, port `5543`, **`77/77` pytest twice**) + clean `constraints.txt` venv *(after historical interim check on `2842690`, `68/68`)* |
| **D. Human UAT (Devansh Sharma)** | Completed project-owner human UAT (`UAT-01`–`UAT-04`, `28/28 PASS`, `2026-12-13` attestation, zero issues reported; [`UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md)) |
| **E. Hosted / External Check** | Render (`https://apexline-zjlr.onrender.com`, switched to `main` per project owner) verified post-merge (`HTTP 200 ok`, 5 pages, updated `"served from PostgreSQL"` footer confirming merged `9d0040e` → `bda5c8c` changes, `assets/screenshots/post-merge-uat/`); historical pre-merge `d013027` captures archived in `final-release-qa/` & `simulated-uat/`; Neon PG 18.7 (`Apexline`, `production`, `apexline_app`) least-privilege audit confirmed `2026-12-13` via `neondb_owner` SQL Editor session (see Section 5) |

## 1. GitHub commit and push details
Harsh's P5 verification branch was pushed and merged into `main` via **PR #4**, followed by **`devansh-final-verification` ([PR #5](https://github.com/Devansh54/ApexLine/pull/5))**, which was **MERGED** into `main` on `2026-12-13T05:21:16Z` (`bda5c8c`), post-merge evidence branch **`docs/post-merge-simulated-uat` ([PR #6](https://github.com/Devansh54/ApexLine/pull/6))**, which was **MERGED** into `main` on `2026-12-13T05:49:44Z` (`fbaf631`), and final closeout documentation (**PR #7**).

| Field | Value |
|---|---|
| Merged P5 branch (PR #4) | `p5-qa-verification-2` (`MERGED` into `main` at `2026-12-10T06:28:59Z`) |
| Harsh P5 commit hash | `92da3dc7b18b8d41dccde35d41f33ecbe8b449bd` (`92da3dc`) |
| `main` merge commit hash | `abb2849cdf1e734d2312f0034cf0fc085929c073` (`abb2849`) |
| PR #4 link | `https://github.com/Devansh54/ApexLine/pull/4` |
| Unmerged PR #4 branch commit | `af25b2a` on `origin/p5-qa-verification-2` added `.streamlit/secrets.toml.example`; included safely on `devansh-final-verification` |
| **PR #5 branch & status** | `devansh-final-verification` (`https://github.com/Devansh54/ApexLine/pull/5`, **MERGED** into `main` at `2026-12-13T05:21:16Z`) |
| **PR #5 merge commit (`main`)** | `bda5c8c2e5524d38d27b0b82e0b288fab9dcd411` (`bda5c8c`, including `d013027`, `9d0040e`, and `39c4272`) |
| **PR #6 branch & status (Post-Merge Docs)** | `docs/post-merge-simulated-uat` (`https://github.com/Devansh54/ApexLine/pull/6`, **MERGED** into `main` at `2026-12-13T05:49:44Z`) |
| **PR #6 merge commit (`main`)** | `fbaf63107a2fcfdc5dd23f6ea70992afee70e889` (`fbaf631`) |
| **Final Closeout Branch (PR #7)** | `docs/final-uat-g5-closeout` — records Human UAT `28/28 PASS`, Gate `G5` APPROVED, and `P5` COMPLETED (`0` code/SQL/test edits) |
| **Final Tested Code Baseline (P5)** | `efc7957760b05c2ebc973f958761c42606818363` (`efc7957`) — `77/77` pytest twice & clean-commit Docker acceptance |
| P5 Doc Reconciliation Commit | `f2b6db2cd56b0a8eef241c55e33351ba35977550` (`f2b6db2`, following `a14744c`) — doc-only reconciliation |
| **UI Redesign Commit (Historical Milestone)** | `d013027a675dcc1113ba53635eb55347f71f8cb9` (`d013027`) — `78/78` pytest, `axe-core` audit, `18` screenshots in `assets/screenshots/redesign-qa/` |

## 2. Updated QA and UAT reports
| Document | Content |
|---|---|
| `docs/qa/FINAL_ACCEPTANCE_REPORT.md` | Full QA report, traceability matrix (`FR-01`–`FR-15`, `NFR-01`–`NFR-10`), and 30-item AC table |
| `docs/qa/E2E_AND_UAT_REPORT.md` | Sections 8–11: dataset checks, `77/77` test repeatability, Playwright Chrome & Linux screenshots, post-fix performance |
| `docs/qa/SIMULATED_UAT_REPORT.md` | Pre-merge AI-assisted Playwright walkthrough (`UAT-01`–`UAT-04`, `28/28` steps, `assets/screenshots/simulated-uat/`); explicitly **not** independent human UAT |
| `docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md` | Post-merge AI-assisted Playwright walkthrough on live Render `main` + desktop/tablet/mobile responsive checks (`28/28` steps, `19` PNGs in `assets/screenshots/post-merge-uat/`); explicitly **not** independent human UAT |
| `docs/qa/UAT_REVIEWER_PACK.md` | Completed project-owner human UAT record (`Devansh Sharma`, `2026-12-13`, **`28/28 PASS`**, zero issues reported) |
| `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md` | Step-by-step Docker Compose procedure with expected results and evidence sheet |
| `docs/qa/DEFECT_LOG.md`, `APEXLINE_ISSUES.md` | DEF-001 to DEF-012 (all resolved/mitigated) |
| `docs/qa/RELEASE_CHECKLIST.md` | Updated checklist with class tags |
| `docs/DEPLOYMENT_GUIDE.md` | Env-var table, startup, health checks, hosted configuration, status |

## 3. Test results and screenshots
| Result | Class |
|---|---|
| Dataset: 125 raw 2025 files (`2,176,472` bytes) verified across Windows & Linux | A / C |
| Windows Docker fresh clone (`efc7957`, after earlier `abb2849`/`2842690` checks), pipeline twice, restart/outage/persistence, `verify_2025_load.py` (`16/16`) | C |
| Clean Python 3.12 venv (`-r requirements.txt -c constraints.txt`, direct `Pillow`), `pip check` (`0` broken), Python 3.12 `pip-audit` (`0` CVEs), `bandit` (`0` High across `5,050` LOC; `2` low-confidence notices), `python -m pytest`: **`78/78` passed (`52.19s` on disposable PG16 `5543`) on `d013027`** *(following **`77/77` passed twice** on `efc7957`)* | C |
| Linux native fresh clone (`0b4763a` + P5 patch): `scripts/verify_2025_load.py` 16/16 PASS; `pytest`: 67/67 passed (10.9 s) *(historical baseline)* | A |
| Browser inspection (Windows 11 Playwright Chrome across `1440×900`, `768×1024`, `390×844` + `assets/screenshots/final-qa/` & Linux Chromium 158): all 5 populated pages, SVG fallback, DB down, `0` broken imgs, `0` overflow | A / C |
| Windows 11 Performance (`5` cold + `25` warm AppTest runs/page): post-fix (`efc7957` host, Streamlit 1.56.0) cold medians `105.9–314.1 ms`, warm medians `32.6–222.3 ms`; constrained `1.68.0` run (`E2E` Sec 10.3) cold `273.8–485.4 ms`, warm `168.3–355.3 ms`; `26` SQL queries `0.034–2.655 ms` median (`5` runs each) | C |
| Linux Performance (1 CPU): warm renders `110.8–249.7 ms` median, cold `159.2–275.1 ms`; 26 queries `<= 3.80 ms` | A |
| Read-only role (`apexline_ro`) runs all pages; secrets file supplies `DATABASE_URL`; `DELETE` refused | A |
| AI-assisted Playwright simulated UAT (`UAT-01`–`UAT-04`, `28/28` steps pre-merge `docs/qa/SIMULATED_UAT_REPORT.md` & post-merge live `main` `docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`; **not** human sign-off) | E / C |

Screenshots: `assets/screenshots/post-merge-uat/` (`19` post-merge live Render `main` + responsive `1440×900`/`768×1024`/`390×844` + disposable PG16 outage/recovery captures), `assets/screenshots/simulated-uat/` (`15` pre-merge Playwright captures), `assets/screenshots/final-release-qa/` (`7` live Render captures), `assets/screenshots/redesign-qa/` (`18` Playwright captures of `d013027`), `assets/screenshots/final-qa/` (`9` captures of `efc7957`), `assets/screenshots/populated/` (`17`, Linux Chromium), and `assets/screenshots/qa-no-data/` (`12`).

## 4. Docker verification summary
Final clean-commit Windows 11 Docker Compose acceptance runs against disposable `apexline-postgres-final-qa` (`postgres:16.16`, volume `apexline_pgdata_final_qa`, `127.0.0.1:5543`). Health (`--wait`), clean `-c constraints.txt` venv (`44` constrained packages including direct `Pillow`, `0` unpinned), pipeline twice, `verify_2025_load.py` (`16/16 PASS`), `pytest` twice (`77/77 PASS` on port `5543`), `apexline_ro` read-only role enforcement, both Streamlit CLI entry points (`200 ok`), container restart, DB-down error isolation, DB recovery, `down` without `-v` persistence, and safe `-v` teardown all pass while leaving `apexline-postgres`, `apexline_pgdata`, `courtiq_postgres`, and `pharmasense-db` untouched. Full evidence table is in `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md` and `docs/qa/FINAL_ACCEPTANCE_REPORT.md`.

## 5. Remaining limitations and deployment status
| Item | Status |
|---|---|
| Docker Compose fresh-clone verification | **Completed (Windows 11, C)** (`DOCKER_FRESH_CLONE_VERIFICATION.md`) |
| Human UAT-01 to UAT-04 sign-off | **COMPLETE — 28/28 PASS (D)**. Attested by **Devansh Sharma** on `2026-12-13` with zero issues reported ([`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md); separate human screenshots & per-scenario timestamps not captured) |
| Hosted deployment (`Render` + `Neon PG 18.7`) | **VERIFIED POST-MERGE ON `main` & NEON AUDIT CONFIRMED (2026-12-13)**. Project owner switched Render branch to `main`; `https://apexline-zjlr.onrender.com/_stcore/health` returns `HTTP 200 ok`, Playwright Chrome verified all 5 pages (`assets/screenshots/post-merge-uat/`), and the live footer displays `"served from PostgreSQL"` (confirming `9d0040e` → `bda5c8c` changes are live; authenticated Render dashboard UI/CLI unavailable to read exact commit SHA directly). Historical pre-merge `d013027` captures remain archived in `final-release-qa/` & `simulated-uat/`. On `2026-12-13`, the project owner completed a direct Neon SQL privilege audit of `apexline_app` (`Apexline`, `production`, PG `18.7`): role attributes/memberships, `has_table_privilege()` (`SELECT` only), and DB/schema privileges matched least-privilege policy (`neondb_owner` SQL Editor session; no separate login session as `apexline_app` established). |
| Accessibility & assistive screen-reader audit | Responsive checks (`1440×900`, `768×1024`, `390×844`, `0` overflow) & `axe-core` WCAG 2.0/2.1 AA audit completed on `d013027` (`0` contrast/alt/label/heading violations in app code; `3` Streamlit `1.68.0` sidebar framework notices); dedicated screen-reader AT audit not performed |
| Packages (`DEF-007`) | **Resolved**: `requirements.txt` declares direct `Pillow>=11.0,<14.0` and `constraints.txt` pins all `44` packages (`pip check` clean, Python 3.12 `pip-audit` `0` CVEs, `78/78` tests passed) |

Open defects: **0** Blocker, **0** Critical, **0** High, **0** Medium, **0** Low. All defects (`DEF-001`–`DEF-012`) are resolved/mitigated and covered by automated regression tests (`78/78` passing on `d013027`; `77/77` twice on `efc7957`).

## 6. Final Closeout Summary
All release verification, acceptance, and governance records are finalized and cross-linked:
- **Human UAT (`28/28 PASS`):** [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md)
- **E2E & UAT Ledger:** [`docs/qa/E2E_AND_UAT_REPORT.md`](E2E_AND_UAT_REPORT.md)
- **Post-Merge Live Simulated UAT (`28/28` + `19` PNGs):** [`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`](POST_MERGE_SIMULATED_UAT_REPORT.md)
- **Final Acceptance Report (`AC-01`–`AC-30`):** [`docs/qa/FINAL_ACCEPTANCE_REPORT.md`](FINAL_ACCEPTANCE_REPORT.md)
- **Release Checklist (`0` release-blocking items):** [`docs/qa/RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)
- **Authoritative Phase Tracker (`P5` COMPLETED, `G5` APPROVED):** [`docs/team_execution/PROJECT_PHASE_TRACKER.md`](../team_execution/PROJECT_PHASE_TRACKER.md)

**Technical Non-Blocking Limitations Retained:** (1) Dedicated assistive screen-reader AT audit was not performed alongside automated `axe-core` WCAG AA / keyboard checks; (2) Neon `2026-12-13` privilege audit SQL Editor session authenticated as `neondb_owner` while evaluating `apexline_app` privileges explicitly (no separate interactive SQL login as `apexline_app` established); (3) Residual DNS-rebinding TOCTOU window in `load_driver_headshot_bytes()` documented in `FINAL_ACCEPTANCE_REPORT.md` Section 3.3; (4) Render dashboard UI/CLI unavailable from workspace to read deployed commit SHA directly (live `main` verified via `/_stcore/health` `200 ok` and updated `"served from PostgreSQL"` footer).

## 7. Files in PR #4, PR #5, PR #6 & Final Closeout (PR #7)
- **Merged in PR #4 (`92da3dc` / `abb2849`):** `tests/regression/test_p5_resilience.py`, `scripts/verify_2025_load.py`, `assets/screenshots/` (29 images), `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md`, `docs/qa/UAT_REVIEWER_PACK.md`, `docs/qa/P5_FINAL_HANDOVER_REPORT.md`, and QA/deployment updates.
- **Merged in PR #5 (`devansh-final-verification` -> `bda5c8c`):** `requirements.txt` (`Pillow>=11.0,<14.0`), `constraints.txt` (`44` pins, `DEF-007`), `.streamlit/config.toml`, `.streamlit/secrets.toml.example`, `assets/apexline_mark.svg`, `app/components/theme.py`, `app/main.py` (`DEF-010`), `app/components/ui_helpers.py` (`DEF-006`, `DEF-008`, PostgreSQL footer), `app/pages/*`, `app/components/charts.py` (`DEF-009`), `assets/screenshots/{final-qa,redesign-qa,final-release-qa,simulated-uat}/`, `tests/*` (`78` total tests), `docs/qa/{FINAL_ACCEPTANCE_REPORT,SIMULATED_UAT_REPORT}.md`, and synchronized docs. SQL (`sql/`) and P0–P3 modules (`src/`) unchanged.
- **Merged in PR #6 (`docs/post-merge-simulated-uat` -> `fbaf631`):** `docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`, `assets/screenshots/post-merge-uat/` (`19` PNGs), and reconciled release documentation.
- **Final Closeout (PR #7):** Updated governance/QA docs to record Human UAT (`28/28 PASS`), Gate **`G5` APPROVED**, Phase **`P5` COMPLETED**, and final release **APPROVED** (`0` code/SQL/test/dependency changes).

**APEXLINE — PROJECT COMPLETED. Phase P5 COMPLETED, Human UAT PASSED (28/28), Gate G5 APPROVED by Devansh Sharma (`2026-12-13`), Final Release APPROVED.**
