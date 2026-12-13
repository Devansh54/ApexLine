# ApexLine — Project Phase Tracker & AI Execution Governance

**Single Source of Truth for Phase Ownership, Sequential Handovers, and AI Agent Onboarding**  
**Repository:** `https://github.com/Devansh54/ApexLine`  
**SDLC Model:** Incremental SDLC with formal stage gates (`G0`–`G5`)  
**Mandatory Execution Sequence:** **Devansh → Mansi → Nilakshi → Harsh**

---

## 1. Mandatory AI Agent Onboarding Instructions

Every AI coding agent (or developer) cloning or opening **ApexLine** MUST follow these rules in order before modifying any file:

1. **Read this file first** (`docs/team_execution/PROJECT_PHASE_TRACKER.md`).
2. **Identify which team member and phase you are assisting** (`Devansh`, `Mansi`, `Nilakshi`, or `Harsh`).
   - **If you cannot establish which team member you are working for, STOP and ask the user before making any implementation changes.**
3. **Verify phase status in Section 2 below:**
   - Only work on a phase whose status is `READY TO START`, `IN PROGRESS`, `TESTING`, or `REJECTED / REQUIRES FIXES` for your assigned owner.
   - **If the phase is `BLOCKED`, or another person's phase is currently active, DO NOT implement that work.**
4. **Verify prerequisite gates are approved:** Confirm that the preceding phase (`G0`–`G4`) is marked `COMPLETED` / approved by Devansh.
5. **Read your phase's dedicated instruction document** listed in Section 3.
6. **Inspect the actual repository files, PostgreSQL schema (`sql/schema.sql`), views (`sql/views.sql`), query catalogue (`docs/query_catalogue.md`), and data dictionary (`docs/data_dictionary.md`)** before writing code.
7. **Work strictly within your assigned phase and owned directories.** Do not refactor or overwrite earlier completed phases (`P0`–`P4`) without documented defect escalation and Devansh approval.
8. **Follow all testing requirements:** Execute unit, integration, and regression tests against the real repository and PostgreSQL database; never fabricate or skip tests.
9. **Update this tracker and prepare the handover report** upon completing your work (setting your phase to `READY FOR REVIEW`—never `COMPLETED`).
10. **Stop and wait for explicit approval from Devansh** before any release or transition.

---

## 2. Official Phase Status Board

**Allowed Status Values:**  
`BLOCKED` | `READY TO START` | `IN PROGRESS` | `TESTING` | `READY FOR REVIEW` | `COMPLETED` | `REJECTED / REQUIRES FIXES`

| Phase | Owner | Responsibility | Gate | Current Status | Handover Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P0** | Devansh | Planning and technical baseline | `G0` | **COMPLETED** | Approved baseline (`docs/reconciliation_and_baseline.md`, `docs/task_dependency_map.md`), `.env.example`, `requirements.txt`, `pytest.ini`. |
| **P1** | Devansh | API integration and raw data extraction | `G1` | **COMPLETED** | OpenF1 2025 client, discovery manifest, atomic raw storage, and reconciliation (`120/120` race endpoints captured, idempotent cache verified). |
| **P2** | Devansh | Transformation, validation and PostgreSQL | `G2` | **COMPLETED** | PostgreSQL 16 (`docker-compose.yml`), `sql/schema.sql`, Pandas ETL, integrity checks, full 2025 dataset loaded (`25 passed` tests). Gate `G2` approved. |
| **P3** | Mansi | SQL analytics | `G3` | **COMPLETED – G3 APPROVED** | Independent QA review & corrections completed (`sql/views.sql`, `sql/queries.sql` Q01–Q26, `src/analytics/`, `docs/query_catalogue.md`). `43/43` tests passed. Gate `G3` approved. |
| **P4** | Nilakshi | Streamlit application | `G4` | **COMPLETED – G4 APPROVED** | Integrated PR #3 (`9a9a3c3`), corrected UI/chart/filter/caching/error-handling defects across `app/`, verified `54/54` unit + integration/E2E tests + live Streamlit health `200 ok`. Gate `G4` approved. |
| **P5** | Harsh | Final integration, testing and deployment | `G5` | **READY FOR FINAL REVIEW** | PR #4 merged (`abb2849`) and **PR #5 merged (`bda5c8c`, `2026-12-13`)**: resolved `DEF-005`–`DEF-012` (`77/77` pytest twice on `efc7957`), completed Pit Wall Control Room UI redesign (historical commit `d013027`, `78/78` pytest on disposable PG16 `5543`, Python 3.12 `pip-audit` `0` CVEs, `bandit` `0` High, `axe-core` WCAG AA), documented the `2026-12-13` Neon `apexline_app` privilege audit (`neondb_owner` SQL Editor session), and completed both pre-merge ([`SIMULATED_UAT_REPORT.md`](../qa/SIMULATED_UAT_REPORT.md)) and post-merge live `main` Render simulated UAT ([`POST_MERGE_SIMULATED_UAT_REPORT.md`](../qa/POST_MERGE_SIMULATED_UAT_REPORT.md), `28/28` steps, `19` PNGs in `assets/screenshots/post-merge-uat/`, PR #6 OPEN for review). Pending: formal human `UAT-01`–`UAT-04` and Devansh Gate `G5` approval. |

> **Governance Rule:** Only **Devansh** (Project Coordinator) may approve stage gates (`G0`–`G5`) and transition a phase from `READY FOR REVIEW` to `COMPLETED` (or `REJECTED / REQUIRES FIXES`).

---

## 3. Team Execution Instruction Documents

| Phase | Owner | Instruction Document | Status |
| :--- | :--- | :--- | :--- |
| **P0–P2** | Devansh | `docs/reconciliation_and_baseline.md`, `docs/task_dependency_map.md`, `docs/data_dictionary.md` | Completed |
| **P3** | Mansi | [P3_MANSI_SQL_ANALYTICS.md](P3_MANSI_SQL_ANALYTICS.md) | Completed (`G3` Approved) |
| **P4** | Nilakshi | [P4_NILAKSHI_STREAMLIT_APPLICATION.md](P4_NILAKSHI_STREAMLIT_APPLICATION.md) | Completed (`G4` Approved) |
| **P5** | Harsh | [P5_HARSH_FINAL_INTEGRATION_DEPLOYMENT.md](P5_HARSH_FINAL_INTEGRATION_DEPLOYMENT.md) | Ready for Final Review (awaiting Gate `G5` & human UAT) |

---

## 4. Strict Sequential Execution & Collision Prevention

1. **Active Owner Rule:** Only **one** implementation owner is active at any point in time (`Devansh → Mansi → Nilakshi → Harsh`). Currently, **Harsh (P5)** is the sole active owner.
2. **Module Ownership Boundaries:**
   - **Devansh (`P0`–`P2`):** `src/config.py`, `src/ingestion/`, `src/transformation/`, `src/validation/`, `src/database/`, `sql/schema.sql`, `docker-compose.yml`.
   - **Mansi (`P3`):** `sql/views.sql`, `sql/queries.sql`, `src/analytics/`, P3 tests, and `docs/query_catalogue.md`.
   - **Nilakshi (`P4`):** `app/` (`app/main.py`, `app/pages/`, `app/components/`, `app/data_access/`) and P4 UI tests.
   - **Harsh (`P5`):** End-to-end integration/regression/UAT test reports (`docs/qa/`), `tests/regression/`, deployment configuration/guide (`docs/DEPLOYMENT_GUIDE.md`), and final `README.md`.
3. **Defect Routing:** If a defect is discovered in an upstream component, log it in `docs/qa/DEFECT_LOG.md` and route it to the original owner (`Devansh`, `Mansi`, or `Nilakshi`) rather than rewriting upstream code independently.
4. **Contract Freeze:** `sql/schema.sql` (`G2`), `sql/views.sql` / `src/analytics/contracts.py` (`G3`), and `app/` contracts (`G4`) are frozen unless changed via an approved defect/change request.

---

## 5. Mandatory Phase Completion Protocol (For All AI Agents & Owners)

At the end of every phase, the executing AI agent **MUST**:

1. **Stop implementation** for any subsequent phase.
2. **Run all relevant tests** (unit, integration, UI/E2E, and full regression tests).
3. **Generate a factual test summary** (exact commands run and observed pass/fail counts).
4. **Update this tracker** (`docs/team_execution/PROJECT_PHASE_TRACKER.md`), changing the active phase status to `READY FOR REVIEW` (never `COMPLETED`).
5. **Update the relevant phase task/contract/release documentation**.
6. **List all files created and modified** during the phase.
7. **Document any outstanding issues, edge cases, or limitations.**
8. **Produce a formal handover/release report** for Devansh's gate review.
9. **Announce clearly:**
   > `YOUR ASSIGNED PHASE IS COMPLETE – READY FOR FINAL PROJECT REVIEW.` *(for P5)*
10. **State explicitly:**
    > `STOP: Await final release approval from Devansh.`

---

## 6. Authoritative Project References

- **Original Assignment Specification:** `F1 Pit Wall Analytics - Final DA Project.pdf`
- **Business Requirements:** `Business Analysis and Requirements.docx` (`APL-BA-001`)
- **System Architecture & Roadmap:** `System Architecture and Implementation Plan.docx` (`APL-TECH-001`)
- **Reconciled Baseline & API Findings:** `docs/reconciliation_and_baseline.md`
- **WBS & Dependency Matrix:** `docs/task_dependency_map.md`
- **PostgreSQL Schema & Data Dictionary:** `sql/schema.sql`, `docs/data_dictionary.md`
- **SQL Views, Queries & Contracts:** `sql/views.sql`, `sql/queries.sql`, `docs/query_catalogue.md`, `src/analytics/`
- **Streamlit Application Entry Point:** `app/main.py` (`python -m streamlit run app/main.py`)
- **Local Environment Setup:** `.env.example`, `docker-compose.yml`, `requirements.txt`, `pytest.ini`

---

## 7. Handover & Gate Approval Log

| Gate | Transition | Approved By | Date | Evidence Summary |
| :--- | :--- | :--- | :--- | :--- |
| `G0` | `P0 -> P1` | Devansh | 2026-12-04 | Requirements reconciled (`docs/reconciliation_and_baseline.md`), OpenF1 2025 endpoints smoke-tested, baseline structure created. |
| `G1` | `P1 -> P2` | Devansh | 2026-12-04 | `120/120` 2025 Grand Prix race endpoints captured (`data/raw/year=2025/`), idempotent cache rerun verified, `14/14` P0–P1 unit tests passed. |
| `G2` | `P2 -> P3` | Devansh | 2026-12-04 | PostgreSQL 16 (`apexline-postgres` on `127.0.0.1:5433`) healthy, `sql/schema.sql` applied, full 2025 dataset loaded (`0` rejected, `479` results, `821` pit stops, `1,318` stints, `24` weather rows), `25/25` unit + integration tests passed. |
| `G3` | `P3 -> P4` | Devansh (QA Review) | 2026-12-06 | Reviewed PR #1 (`a88a4b5`), rejected/excluded out-of-scope `dashboard/app.py` from open PR #2, corrected SQL defects (`Q04`, `Q08`–`Q26` & `sql/views.sql`), updated `src/analytics/` contracts & `docs/query_catalogue.md`, verified `43/43` unit + PostgreSQL integration tests (`EXPLAIN ANALYZE` `< 3.1 ms` per query), and prepared `P4_NILAKSHI_STREAMLIT_APPLICATION.md`. |
| `G4` | `P4 -> P5` | Devansh (QA Review) | 2026-12-08 | Integrated PR #3 (`9a9a3c3`), built `app/components/` (`ui_helpers.py`, `charts.py` horizontal compound-coloured stint timeline), added `@st.cache_data` in `app/data_access/analytics.py`, fixed missing filters (`Race Explorer`, `Team Comparison`, `Pit Wall`), `NaN` guards, and sanitized DB errors; verified `54/54` unit + integration/E2E `AppTest` tests + live Streamlit `/_stcore/health` `200 ok`; prepared `P5_HARSH_FINAL_INTEGRATION_DEPLOYMENT.md`. |
| `G5` | `P5 -> Release` | *Pending Devansh* | — | *`READY FOR FINAL REVIEW` (PR #5 merged into `main` at `bda5c8c`; post-merge evidence PR #6 `docs/post-merge-simulated-uat` OPEN for review): `DEF-001`–`DEF-012` resolved (`78/78` pytest, `axe-core` WCAG AA, `0` CVEs, `0` High Bandit), post-merge Render verification on `main` (`https://apexline-zjlr.onrender.com`, `HTTP 200 ok`, updated `"served from PostgreSQL"` footer), `2026-12-13` Neon PG 18.7 `apexline_app` privilege audit (`neondb_owner` SQL Editor session), and pre-/post-merge AI-assisted simulated UAT (`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`). Pending: formal human `UAT-01`–`UAT-04` sign-offs and Devansh's explicit Gate `G5` approval.* |
