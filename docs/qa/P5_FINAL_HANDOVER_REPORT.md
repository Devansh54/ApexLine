# ApexLine: P5 Handover Report for Devansh (Gate G5 review)

**QA owner:** Harsh  **Approver:** Devansh  **Date:** 2026-12-09
**P5 status:** `IN PROGRESS`. This report is submitted for review. It does not approve G5 or declare a release.

## How to read the evidence
| Class | Meaning |
|---|---|
| **A. Native** | Verified by QA on Linux with **native PostgreSQL 16**. This is not Docker evidence |
| **B. Reported** | Reported earlier from the Windows Docker setup; not reproduced by QA |
| **C. Devansh** | Docker Compose fresh-clone verification on Windows, to be performed by Devansh |
| **D. Humans** | Human UAT sign-off |
| **E. Blocked** | Hosted deployment |

## 1. GitHub commit and push details
**Not yet committed or pushed.** The QA sandbox has no GitHub credentials, so no commit hash exists. Harsh performs the push:
```bash
git checkout main && git pull
git checkout -b p5-qa-verification
git apply apexline-p5-verification.patch
git status --short                       # review; expect no .env, data/ or credentials
git add -A && git commit -F SUGGESTED_COMMIT_MESSAGE.txt
git push -u origin p5-qa-verification    # no force-push
```
Fill in after pushing:

| Field | Value |
|---|---|
| Branch | |
| Commit hash | |
| GitHub link | |
| `git status` after push | clean / synchronised: |

The patch applies cleanly to a fresh clone of `main` (`0b4763a`) and includes no data, `.env`, credentials or database dumps.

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
| Dataset: archive extracted to 125 files, SHA-256 `37a2bd1d…8f45` (no reference hash supplied to compare) | A |
| Pipeline on a fresh clone plus patch, run twice: exit 0, counts unchanged | A |
| `scripts/verify_2025_load.py`: 16 of 16 PASS (9 table counts, 702 stationary stops, 9 invalid stints, 5 views) | A |
| `python -m pytest`: **67 collected, 67 passed, 0 failed, 0 skipped**, 10.9 s | A |
| First fresh-clone attempt: 3 errors from the intentional database-name guard (`apexline` required); not a defect, repeated correctly | A |
| Windows `pytest`: 57 passed (before the 10 P5 tests were added) | B |
| Real-browser inspection of all 5 populated pages, no-data and database-down states | A |
| Performance (1 CPU): warm renders 110.8–249.7 ms median, cold 159.2–275.1 ms; 26 queries ≤ 3.8 ms | A |
| Read-only role runs all pages; secrets file supplies `DATABASE_URL`; `DELETE` refused | A |
| Agent UAT walkthrough: UAT-01 to UAT-04 passed (**not** human sign-off) | A |

Screenshots: `assets/screenshots/populated/` (17, with data) and `assets/screenshots/qa-no-data/` (12: empty database, database down, and chart label checks using synthetic input, labelled as such). The README shows four of them.

## 4. Docker verification instructions
`docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md` gives the exact PowerShell commands, expected output and an evidence sheet. Key points: a disposable stack (override file, container `apexline-postgres-fresh`, volume `apexline_pgdata_fresh`, port 5543) so your real stack is untouched; `DB_NAME` stays `apexline`; never run `down -v` without the override. The compose file and override were validated with `docker compose config` only. **No container has been started by QA** (class C).

## 5. Remaining limitations and deployment status
| Item | Status |
|---|---|
| Docker Compose fresh-clone verification | **Pending: Devansh (C)** |
| Human UAT-01 to UAT-04 sign-off | **Pending: human reviewers (D)**. Pack is ready; Harsh must recruit them |
| Hosted deployment | **NOT VERIFIED / BLOCKED (E)**. Configuration and prerequisites are documented; nothing has been deployed publicly |
| Push to GitHub | Pending: Harsh |
| Reference SHA-256 for the data archive | Ask Devansh |
| Keyboard, small-screen and Race Explorer team/driver filter checks; "Refresh Cached Data" in a browser | Not done |
| Performance | Single-CPU Linux; indicative only; differs from the Windows figures |
| Packages | `requirements.txt` has ranges; QA used newer versions than the Windows run, all tests passed (DEF-007) |

Open defects: DEF-010 (Medium: plain `streamlit run` import failure, relevant to hosting), DEF-005 to DEF-009 and DEF-011 (Low). No open Blocker, Critical or High defects.

## 6. Final release checklist
See `docs/qa/RELEASE_CHECKLIST.md`. Summary: criteria 1, 2, 3, 5, 6 pass (native); 4, 7, 8, 9, 10 partial; 11 not yet satisfied; 12 pending your decision.

## 7. Files in this change
New: `tests/regression/test_p5_resilience.py` (10 tests), `scripts/verify_2025_load.py` (read-only), `.streamlit/secrets.toml.example`, `assets/screenshots/` (29 images), `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md`, `docs/qa/UAT_REVIEWER_PACK.md`, `docs/qa/P5_FINAL_HANDOVER_REPORT.md`. Modified: `README.md`, `docs/DEPLOYMENT_GUIDE.md`, `docs/qa/E2E_AND_UAT_REPORT.md`, `docs/qa/DEFECT_LOG.md`, `docs/qa/RELEASE_CHECKLIST.md`, `APEXLINE_ISSUES.md`, `docs/team_execution/PROJECT_PHASE_TRACKER.md`. Application code, SQL and existing tests were not changed.

**Not approved, not released.** Please review and request any corrections before deciding on G5.
