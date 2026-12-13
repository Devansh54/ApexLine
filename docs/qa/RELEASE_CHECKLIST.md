# ApexLine: Phase P5 Release Checklist & Gate G5 Readiness

**Phase:** `P5` | **Owner:** Harsh | **Gate Approver:** Devansh | **Updated:** 2026-12-13
**P5 status:** `READY FOR FINAL REVIEW`. G5 is **not** approved; final approval remains with Devansh.

**Legend:** **A** = verified natively (Linux, native PostgreSQL 16) | **B** = initial Windows run (2026-12-08) | **C** = verified on Windows 11 Docker Compose fresh clone (2026-12-10) | **D** = pending human reviewers | **E** = blocked

| # | P5 Acceptance Criterion | Status | Class and evidence |
| :---: | :--- | :--- | :--- |
| 1 | End-to-end data flow integrates cleanly | **PASS (Docker & Native)** | A (Linux native) + C (Windows Docker fresh clone at `efc7957` after initial `abb2849`/`2842690` checks: pipeline twice, `verify_2025_load.py` `16/16 PASS`). |
| 2 | Full regression suite passes with 0 failures | **PASS: 78/78 (`d013027`) / 77/77 (twice on `efc7957`)** | Latest UI redesign `d013027`: `78 collected, 78 passed, 0 failed, 0 skipped` (`52.19s` on disposable PG16 `5543`). Prior P5 baseline `efc7957`: `77 passed` twice (`26.34s` & `25.80s` host; `31.66s` & `30.82s` Docker). |
| 3 | E2E across all 5 pages and filters | **PASS (Post-Merge & Pre-Merge Render, Local RO Docker, Browser & Native)** | Post-merge live Render on `main` (`https://apexline-zjlr.onrender.com`, `assets/screenshots/post-merge-uat/`, `28/28` steps, `0` console errors) and local RO `apexline_ro` Playwright Chrome (`redesign-qa/` on historical `d013027`, plus pre-merge `final-release-qa/`, `final-qa/` on `efc7957`, & Linux Chromium), `14/14` SQL contracts, `20/20` headshots + `#43` SVG fallback, `AppTest`, and `DEF-008`–`DEF-010`. |
| 4 | UAT completed with observed evidence | **PARTIAL: human sign-off pending** | A / B / C / E: AI-assisted Playwright simulated UAT completed both pre-merge ([`SIMULATED_UAT_REPORT.md`](SIMULATED_UAT_REPORT.md)) and post-merge on live `main` (`28/28` steps across `UAT-01`–`UAT-04`, [`POST_MERGE_SIMULATED_UAT_REPORT.md`](POST_MERGE_SIMULATED_UAT_REPORT.md), `assets/screenshots/post-merge-uat/`). **Not independent human UAT.** D: [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md) remains **PENDING** human reviewers. |
| 5 | Zero open Blocker or Critical defects | **PASS** | `DEFECT_LOG.md`: `0` open Blocker, `0` open Critical. |
| 6 | All High defects resolved | **PASS** | `DEF-001` verified on both native Linux and Windows Docker fresh clone. |
| 7 | Performance and accessibility/usability documented | **PASS (`axe-core` + Chrome responsive; AT Pending)** | `5 cold + 25 warm` Windows timings (`32.6–222.3 ms` warm medians) & `Q01`–`Q26` (`0.034–2.655 ms` medians); `axe-core` WCAG 2.0/2.1 AA across all 5 `d013027` pages (`0` contrast/alt/label/heading violations in app code; `3` Streamlit sidebar framework notices), desktop (`1440×900`), tablet (`768×1024`), mobile (`390×844`) all `0` overflow & Tab focus verified. Screen-reader AT audit not run. |
| 8 | Deployment configuration and database-init validated | **PASS (Post-Merge Live Render + Neon Privilege Audit + Local Docker PG16 & Native)** | Live Render (`https://apexline-zjlr.onrender.com`, branch switched to `main` per project owner) returns `HTTP 200 ok` on `/_stcore/health`, connects to Neon PG 18.7 (`Apexline`), verifies all 5 pages, and displays the post-merge `"served from PostgreSQL"` footer (`bda5c8c`). On `2026-12-13`, Devansh confirmed the direct Neon SQL privilege audit of `apexline_app` matched least-privilege policy (executed via SQL Editor as `neondb_owner`; no separate SQL login as `apexline_app`). Disposable Docker PG16 (`5543`) pipeline, health `--wait`, restart, outage/recovery, and persistence verified. |
| 9 | Clean-environment setup reproducible | **PASS** | Clean Docker fresh-clone setup + `Pillow` direct declaration in `requirements.txt` + `constraints.txt` (`pip check` `0` broken, Python 3.12 `pip-audit` `0` CVEs, `78/78` tests). |
| 10 | README and operating guide complete and accurate | **PASS** | `README.md`, `DEPLOYMENT_GUIDE.md`, and `DOCKER_FRESH_CLONE_VERIFICATION.md` match verified Docker, `-c constraints.txt`, and both entry commands (`streamlit run` / `python -m streamlit run`). |
| 11 | Release checklist and handover documents assembled | **PASS (pending external/human items)** | `FINAL_ACCEPTANCE_REPORT.md` (with Requirements Traceability Matrix & 30-item AC table), `SIMULATED_UAT_REPORT.md`, `POST_MERGE_SIMULATED_UAT_REPORT.md`, `DEFECT_LOG.md`, `APEXLINE_ISSUES.md`, `E2E_AND_UAT_REPORT.md`, `P5_FINAL_HANDOVER_REPORT.md`, `PROJECT_PHASE_TRACKER.md`. |
| 12 | Devansh approves final release (G5) | **PENDING APPROVAL** | PR #5 is merged into `main` (`bda5c8c`); documentation PR #6 (`docs/post-merge-simulated-uat`) carries post-merge evidence; formal **Gate `G5` approval** remains strictly PENDING Devansh's decision. |

## Outstanding items by owner
| Owner | Item | Class |
|---|---|---|
| Human reviewers (coordinated by Harsh) | Run UAT-01 to UAT-04 (`docs/qa/UAT_REVIEWER_PACK.md`) and return signed recording tables | D |
| Devansh | Review/merge documentation PR #6 (`docs/post-merge-simulated-uat` -> `main`), and make the formal **Gate `G5`** decision after human UAT completion (`UAT-01`–`UAT-04`) | n/a |
