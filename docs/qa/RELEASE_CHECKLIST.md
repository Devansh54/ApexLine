# ApexLine: Phase P5 Release Checklist & Gate G5 Readiness

**Phase:** `P5` | **Owner:** Harsh | **Gate Approver:** Devansh | **Updated:** 2026-12-09
**P5 status:** `IN PROGRESS`. G5 is **not** approved; approval remains with Devansh.

**Legend:** **A** = verified natively (Linux, native PostgreSQL 16, no Docker) | **B** = reported earlier on Windows, not reproduced | **C** = pending Devansh (Docker Compose, Windows) | **D** = pending human reviewers | **E** = blocked

| # | P5 Acceptance Criterion | Status | Class and evidence |
| :---: | :--- | :--- | :--- |
| 1 | End-to-end data flow integrates cleanly | **PASS (native)** | A: fresh clone + patch, pipeline twice, 16/16 verifier checks. B: Windows run |
| 2 | Full regression suite passes with 0 failures | **PASS (native): 67/67** | A: 67 collected, 67 passed, 0 failed, 0 skipped (10.9 s). B: Windows 57/57 before the P5 tests |
| 3 | E2E across all 5 pages and filters | **PASS (native)** | A: automated plus real-browser inspection. Not exercised: optional Race Explorer team/driver filters |
| 4 | UAT completed with observed evidence | **PARTIAL: human sign-off pending** | A: agent walkthrough passed (not human). D: `UAT_REVIEWER_PACK.md` is ready; no human has run it |
| 5 | Zero open Blocker or Critical defects | **PASS** | `DEFECT_LOG.md`: none open |
| 6 | All High defects resolved | **PASS** | DEF-001 verified on real data |
| 7 | Performance and accessibility/usability documented | **PARTIAL** | A: performance reproduced (single CPU, indicative). B: Windows 30.6–1,252.5 ms. Keyboard and small-screen checks not done |
| 8 | Deployment configuration and database-init validated | **PARTIAL** | A: compose file validated with `docker compose config` only; DB init verified natively. C: container start-up, health, persistence. E: hosted `NOT VERIFIED / BLOCKED` |
| 9 | Clean-environment setup reproducible | **PARTIAL** | A: native fresh clone. C: Docker fresh clone (`DOCKER_FRESH_CLONE_VERIFICATION.md`) |
| 10 | README and operating guide complete and accurate | **PARTIAL** | A: native commands, env-var table, health checks. C: Docker steps unconfirmed |
| 11 | Release checklist and handover documents assembled | **NOT YET SATISFIED** | Documents prepared; push, Docker evidence and human UAT outstanding |
| 12 | Devansh approves final release (G5) | **PENDING APPROVAL** | Not requested as complete; Devansh decides |

## Outstanding items by owner
| Owner | Item | Class |
|---|---|---|
| Devansh | Run `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md` and fill in the evidence sheet | C |
| Human reviewers (coordinated by Harsh) | Run UAT-01 to UAT-04, return the recording tables | D |
| Harsh | Review and apply the patch, commit, push, send final handover | n/a |
| Devansh / Nilakshi | Decide on DEF-010 (entry point) and the Low defects DEF-005 to DEF-009, DEF-011 | n/a |
| Whoever provisions hosting | Hosted deployment (accounts, managed database, secrets) | E |
