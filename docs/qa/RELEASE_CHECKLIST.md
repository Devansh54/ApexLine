# ApexLine: Phase P5 Release Checklist & Gate G5 Readiness

**Phase:** `P5` | **Owner:** Harsh | **Gate Approver:** Devansh | **Updated:** 2026-12-10
**P5 status:** `READY FOR REVIEW`. G5 is **not** approved; final approval remains with Devansh.

**Legend:** **A** = verified natively (Linux, native PostgreSQL 16) | **B** = initial Windows run (2026-12-08) | **C** = verified on Windows 11 Docker Compose fresh clone (2026-12-10) | **D** = pending human reviewers | **E** = blocked

| # | P5 Acceptance Criterion | Status | Class and evidence |
| :---: | :--- | :--- | :--- |
| 1 | End-to-end data flow integrates cleanly | **PASS (Docker & Native)** | A (Linux native) + C (Windows Docker fresh clone `abb2849`, pipeline twice, `verify_2025_load.py` `16/16 PASS`). |
| 2 | Full regression suite passes with 0 failures | **PASS: 68/68** | C: `68 collected, 68 passed, 0 failed, 0 skipped` (`33.84s` in clean `-c constraints.txt` venv, including `DEF-005` & `DEF-012` fixes). A: `67/67` Linux native (`10.9s`). |
| 3 | E2E across all 5 pages and filters | **PASS (Docker & Native)** | A: Linux Chromium 158 browser captures + automated `AppTest`. C: all `14` contracts & repeated `AppTest` page renders on populated Windows Docker DB (`DEF-006` headshots `20/20` `HTTP 200`). Optional desktop Chrome DevTools keyboard/responsive checks unavailable (`DevToolsActivePort` closed). |
| 4 | UAT completed with observed evidence | **PARTIAL: human sign-off pending** | A / B: automated & agent walkthrough passed (`not` human sign-off). D: `UAT_REVIEWER_PACK.md` ready for human reviewers. |
| 5 | Zero open Blocker or Critical defects | **PASS** | `DEFECT_LOG.md`: `0` open Blocker, `0` open Critical. |
| 6 | All High defects resolved | **PASS** | `DEF-001` verified on both native Linux and Windows Docker fresh clone. |
| 7 | Performance and accessibility/usability documented | **PASS (automated) / PARTIAL (manual responsive/keyboard)** | C: `5 cold + 25 warm` Windows timings (`168.3–355.3 ms` warm medians) & `Q01`–`Q26` `EXPLAIN ANALYZE` (`0.034–2.655 ms` medians). A: Linux timings & WCAG recalculation (`2.66:1` -> `6.66:1` AA). Desktop keyboard/mobile viewport checks not done (`DevToolsActivePort` absent). |
| 8 | Deployment configuration and database-init validated | **PASS (Local Docker & Native) / BLOCKED (Hosted)** | C: Docker Compose `apexline-postgres-fresh` health `--wait`, restart, outage/recovery, persistence verified. A: read-only role `apexline_ro` + secrets config verified. E: hosted deployment `NOT VERIFIED / BLOCKED`. |
| 9 | Clean-environment setup reproducible | **PASS** | C: clean fresh-clone Windows Docker setup + `constraints.txt` clean venv (`pip check` clean, `68/68` tests). A: Linux native fresh clone. |
| 10 | README and operating guide complete and accurate | **PASS** | `README.md`, `DEPLOYMENT_GUIDE.md`, and `DOCKER_FRESH_CLONE_VERIFICATION.md` match verified Windows Docker & `-c constraints.txt` commands. |
| 11 | Release checklist and handover documents assembled | **PASS (pending external/human items)** | Reconciled `DEFECT_LOG.md`, `APEXLINE_ISSUES.md`, `E2E_AND_UAT_REPORT.md`, `P5_FINAL_HANDOVER_REPORT.md`, `PROJECT_PHASE_TRACKER.md` on `devansh-final-verification`. |
| 12 | Devansh approves final release (G5) | **PENDING APPROVAL** | Devansh decides after reviewing `devansh-final-verification` PR, `DEF-006`/`008`/`009`/`010` disposition, and human UAT plan. |

## Outstanding items by owner
| Owner | Item | Class |
|---|---|---|
| Human reviewers (coordinated by Harsh) | Run UAT-01 to UAT-04 (`docs/qa/UAT_REVIEWER_PACK.md`) and return signed recording tables | D |
| Devansh / Nilakshi | Authorize/implement or formally accept open `DEF-010` (Medium entry point) and Low `DEF-006`, `DEF-008`, `DEF-009` | n/a |
| Devansh | Review & merge `devansh-final-verification` PR, close obsolete PR #2, and make final Gate `G5` decision | n/a |
| Whoever provisions hosting | Provision cloud host + managed PostgreSQL 16 + secrets for public deployment | E |
