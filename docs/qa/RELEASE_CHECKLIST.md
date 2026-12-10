# ApexLine: Phase P5 Release Checklist & Gate G5 Readiness

**Phase:** `P5` | **Owner:** Harsh | **Gate Approver:** Devansh | **Updated:** 2026-12-10
**P5 status:** `READY FOR FINAL REVIEW`. G5 is **not** approved; final approval remains with Devansh.

**Legend:** **A** = verified natively (Linux, native PostgreSQL 16) | **B** = initial Windows run (2026-12-08) | **C** = verified on Windows 11 Docker Compose fresh clone (2026-12-10) | **D** = pending human reviewers | **E** = blocked

| # | P5 Acceptance Criterion | Status | Class and evidence |
| :---: | :--- | :--- | :--- |
| 1 | End-to-end data flow integrates cleanly | **PASS (Docker & Native)** | A (Linux native) + C (Windows Docker fresh clone at `efc7957` after initial `abb2849`/`2842690` checks: pipeline twice, `verify_2025_load.py` `16/16 PASS`). |
| 2 | Full regression suite passes with 0 failures | **PASS: 77/77 (twice)** | `77 collected, 77 passed, 0 failed, 0 skipped` (`26.34s` and `25.80s` on Windows 11 with hardened image loader & `DEF-005`–`DEF-012` resolved; also verified on clean Docker acceptance). |
| 3 | E2E across all 5 pages and filters | **PASS (Docker, Browser & Native)** | Headless Google Chrome Playwright run (`assets/screenshots/final-qa/`), automated `AppTest`, `14/14` SQL contracts, `20/20` real headshots (`HTTP 200` + `#43` SVG fallback), `DEF-008` readable full-width tables, `DEF-009` `0` `1L`/`2L` SVG labels, `DEF-010` both CLI commands (`200 ok`), plus Linux Chromium captures. |
| 4 | UAT completed with observed evidence | **PARTIAL: human sign-off pending** | A / B / C: automated & Chrome walkthroughs passed (`not` human sign-off). D: `UAT_REVIEWER_PACK.md` updated & ready for human reviewers. |
| 5 | Zero open Blocker or Critical defects | **PASS** | `DEFECT_LOG.md`: `0` open Blocker, `0` open Critical. |
| 6 | All High defects resolved | **PASS** | `DEF-001` verified on both native Linux and Windows Docker fresh clone. |
| 7 | Performance and accessibility/usability documented | **PASS (Chrome responsive note documented)** | `5 cold + 25 warm` Windows timings (`32.6–222.3 ms` warm medians) & `Q01`–`Q26` (`0.034–2.655 ms` medians); WCAG AA contrast (`6.66:1`), `DEF-006` SVG alt badge, `DEF-008` stacked tables, `DEF-009` short-stint threshold; Playwright checked desktop (`1440×900`), tablet (`768×1024`, minor metric label ellipsis while `scrollWidth=768`), mobile (`390×844`, `0` horizontal overflow), and Tab focus. Screen-reader AT audit not run. |
| 8 | Deployment configuration and database-init validated | **PASS (Local Docker & Native) / BLOCKED (Hosted)** | Disposable Docker Compose (`apexline-postgres-final-qa`) health `--wait`, restart, outage/recovery, persistence verified. Read-only role `apexline_ro` + secrets config verified. Hosted deployment `NOT VERIFIED / BLOCKED`. |
| 9 | Clean-environment setup reproducible | **PASS** | Clean Docker fresh-clone setup + `Pillow` direct declaration in `requirements.txt` + `constraints.txt` clean venv (`pip check` `0` broken, `pip-audit` `0` CVEs, `77/77` tests). |
| 10 | README and operating guide complete and accurate | **PASS** | `README.md`, `DEPLOYMENT_GUIDE.md`, and `DOCKER_FRESH_CLONE_VERIFICATION.md` match verified Docker, `-c constraints.txt`, and both entry commands (`streamlit run` / `python -m streamlit run`). |
| 11 | Release checklist and handover documents assembled | **PASS (pending external/human items)** | `FINAL_ACCEPTANCE_REPORT.md` (with Requirements Traceability Matrix & 30-item AC table), `DEFECT_LOG.md`, `APEXLINE_ISSUES.md`, `E2E_AND_UAT_REPORT.md`, `P5_FINAL_HANDOVER_REPORT.md`, `PROJECT_PHASE_TRACKER.md`. |
| 12 | Devansh approves final release (G5) | **PENDING APPROVAL** | PR #5 (`devansh-final-verification`) ready for Devansh's inspection and Gate `G5` decision. |

## Outstanding items by owner
| Owner | Item | Class |
|---|---|---|
| Human reviewers (coordinated by Harsh) | Run UAT-01 to UAT-04 (`docs/qa/UAT_REVIEWER_PACK.md`) and return signed recording tables | D |
| Devansh | Review & merge PR #5 (`devansh-final-verification` -> `main`), and make final Gate `G5` decision | n/a |
| Whoever provisions hosting | Provision cloud host + managed PostgreSQL 16 + secrets for public deployment | E |
