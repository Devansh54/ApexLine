# ApexLine: P5 Handover Report for Devansh (Gate G5 review)

**QA owner:** Harsh  **Approver:** Devansh  **Date:** 2026-12-10 (reconciled post-PR #4)
**P5 status:** `READY FOR REVIEW` (for Gate `G5` decision). This report is submitted for Devansh's final review. It does not approve G5 or declare a release.

## How to read the evidence
| Class | Meaning |
|---|---|
| **A. Native (Linux QA)** | Verified by Harsh's QA run on Linux with **native PostgreSQL 16** (not Docker) |
| **B. Earlier Windows Run** | Initial 2026-12-08 Windows verification before PR #4 (`57/57` pytest) |
| **C. Docker Fresh Clone (Windows)** | Verified 2026-12-10 on Windows 11 Docker Desktop (`apexline-postgres-fresh`, port `5543`) + clean `constraints.txt` venv (`68/68` pytest) |
| **D. Pending: Humans** | Human UAT (`UAT-01` to `UAT-04`) sign-off |
| **E. Blocked** | Hosted deployment (no external cloud account, managed DB URL, or secrets) |

## 1. GitHub commit and push details
Harsh's P5 verification branch was pushed and merged into `main` via **PR #4**, followed by `devansh-final-verification` for final Windows Docker verification, defect fixes (`DEF-005`, `DEF-007`, `DEF-012`), and documentation reconciliation.

| Field | Value |
|---|---|
| Merged P5 branch (PR #4) | `p5-qa-verification-2` (`MERGED` into `main` at `2026-12-10T06:28:59Z`) |
| Harsh P5 commit hash | `92da3dc7b18b8d41dccde35d41f33ecbe8b449bd` (`92da3dc`) |
| `main` merge commit hash | `abb2849cdf1e734d2312f0034cf0fc085929c073` (`abb2849`) |
| Pull Request link | `https://github.com/Devansh54/ApexLine/pull/4` |
| Unmerged branch commit | `af25b2a` on `origin/p5-qa-verification-2` added `.streamlit/secrets.toml.example`; included safely on `devansh-final-verification` |
| Final verification branch | `devansh-final-verification` (ready for Devansh PR review into `main`) |

## 2. Updated QA and UAT reports
| Document | Content |
|---|---|
| `docs/qa/E2E_AND_UAT_REPORT.md` | Sections 8 and 9: dataset checks, counts, 67/67, browser inspection, agent UAT, performance, classification, exact native environment, hosting-configuration checks |
| `docs/qa/UAT_REVIEWER_PACK.md` | The four human UAT scenarios with steps, expected values and sign-off forms; reviewer message template |
| `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md` | Step-by-step Docker Compose procedure with expected results and evidence sheet |
| `docs/qa/DEFECT_LOG.md`, `APEXLINE_ISSUES.md` | DEF-001 to DEF-011 |
| `docs/qa/RELEASE_CHECKLIST.md` | Updated checklist with class tags |
| `docs/DEPLOYMENT_GUIDE.md` | Env-var table, startup, health checks, hosted configuration, status |

## 3. Test results and screenshots
| Result | Class |
|---|---|
| Dataset: 125 raw 2025 files (`2,176,472` bytes) verified across Windows & Linux | A / C |
| Windows Docker fresh clone (`abb2849`), pipeline twice, restart/outage/persistence, `verify_2025_load.py` (`16/16`) | C |
| Clean Python 3.12.10 venv (`-r requirements.txt -c constraints.txt`), `pip check` clean, `python -m pytest`: **68 collected, 68 passed, 0 failed, 0 skipped** (`33.84s`) | C |
| Linux native fresh clone (`0b4763a` + P5 patch): `scripts/verify_2025_load.py` 16/16 PASS; `pytest`: 67/67 passed (10.9 s) | A |
| Browser inspection (Linux Chromium 158): all 5 populated pages, empty DB, DB down | A |
| Windows Chromium DevTools inspection blocked (`DevToolsActivePort` absent); `20/20` non-null driver headshot URLs verified `HTTP 200` on networked Windows (`DEF-006`) | C |
| Windows 11 Performance (`5` cold + `25` warm AppTest runs/page): cold medians `273.8–485.4 ms`, warm medians `168.3–355.3 ms`; `26` SQL queries `0.034–2.655 ms` median (`5` runs each) | C |
| Linux Performance (1 CPU): warm renders `110.8–249.7 ms` median, cold `159.2–275.1 ms`; 26 queries `<= 3.80 ms` | A |
| Read-only role (`apexline_ro`) runs all pages; secrets file supplies `DATABASE_URL`; `DELETE` refused | A |
| Agent UAT walkthrough: UAT-01 to UAT-04 passed (**not** human sign-off) | A / B |

Screenshots: `assets/screenshots/populated/` (17, with data) and `assets/screenshots/qa-no-data/` (12: empty database, database down, and chart label checks using synthetic input, labelled as such). The README shows four of them.

## 4. Docker verification summary
Windows 11 Docker Compose fresh-clone verification passed on `2026-12-10` using `D:\Coorix\ApexLine-final-verification` against disposable `apexline-postgres-fresh` (`postgres:16.16`, volume `apexline_pgdata_fresh`, `127.0.0.1:5543`). Health (`--wait`), pipeline twice, `verify_2025_load.py` (`16/16 PASS`), container restart, DB-down error isolation, DB recovery, `down` without `-v` volume persistence, and clean `-v` teardown all passed while leaving `apexline-postgres`, `apexline_pgdata`, `courtiq_postgres`, and `pharmasense-db` untouched. Full step table is in `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md`.

## 5. Remaining limitations and deployment status
| Item | Status |
|---|---|
| Docker Compose fresh-clone verification | **Completed (Windows 11, C)** (`DOCKER_FRESH_CLONE_VERIFICATION.md`) |
| Human UAT-01 to UAT-04 sign-off | **Pending: human reviewers (D)**. Pack is ready in `docs/qa/UAT_REVIEWER_PACK.md` |
| Hosted deployment | **NOT VERIFIED / BLOCKED (E)**. Configuration (`DEPLOYMENT_GUIDE.md` + `.streamlit/secrets.toml.example`) is ready; no cloud account, managed DB, or public URL exists |
| Keyboard, small-screen, and Windows desktop Chrome DevTools visual checks | Not executed (`DevToolsActivePort` not active on Windows host; Linux Chromium 158 verified all 5 populated pages) |
| Packages (`DEF-007`) | **Resolved**: `constraints.txt` pins the verified Python 3.12 dependency set (`pip check` clean, `68/68` tests passed) |

Open defects: **0** Blocker, **0** Critical, **0** High; **1** Open Medium (`DEF-010`: plain `streamlit run app/main.py` fails unless launched via `python -m streamlit run app/main.py` or `PYTHONPATH=.`; 4-line fix routed to Nilakshi / awaiting Devansh decision); **3** Open Low (`DEF-006` deferred/network check passed `20/20`, `DEF-008` and `DEF-009` routed to Nilakshi / awaiting Devansh decision). Resolved: `DEF-001`–`DEF-005`, `DEF-007`, `DEF-011` (mitigated), `DEF-012`.

## 6. Final release checklist
See `docs/qa/RELEASE_CHECKLIST.md`. Automated, Docker, native PostgreSQL, security, SQL, performance, and documentation criteria pass; Human UAT (`UAT-01`–`UAT-04`), defect sign-off (`DEF-006`/`008`/`009`/`010`), hosted deployment (`NOT VERIFIED / BLOCKED`), and Gate `G5` approval remain with Devansh.

## 7. Files in PR #4 & `devansh-final-verification`
- **Merged in PR #4 (`92da3dc` / `abb2849`):** `tests/regression/test_p5_resilience.py` (10 tests), `scripts/verify_2025_load.py`, `assets/screenshots/` (29 images), `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md`, `docs/qa/UAT_REVIEWER_PACK.md`, `docs/qa/P5_FINAL_HANDOVER_REPORT.md`, and QA/deployment updates across `README.md`, `docs/DEPLOYMENT_GUIDE.md`, `docs/qa/*`, `APEXLINE_ISSUES.md`, `PROJECT_PHASE_TRACKER.md`.
- **Added on `devansh-final-verification`:** `constraints.txt` (`DEF-007`), `.streamlit/secrets.toml.example` (placeholder template matching `af25b2a`), `tests/regression/test_e2e_p5.py` (`DEF-005` populated-DB guard + regression test), `tests/unit/test_transformation_and_validation.py` (`DEF-012` env port isolation), plus synchronized QA/release docs. Application (`app/`), SQL (`sql/`), and P0–P3 source modules (`src/`) were not altered.

**Not approved, not released.** Ready for Devansh's final PR & Gate `G5` decision.
