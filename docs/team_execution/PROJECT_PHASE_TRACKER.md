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
7. **Work strictly within your assigned phase and owned directories.** Do not refactor or overwrite earlier completed phases (`P0`–`P3`) or start future owners' phases (`P5`).
8. **Follow all testing requirements:** Execute unit, integration, and regression tests against the real repository and PostgreSQL database; never fabricate or skip tests.
9. **Update this tracker and prepare the handover report** upon completing your work (setting your phase to `READY FOR REVIEW`—never `COMPLETED`).
10. **Stop and wait for explicit approval from Devansh** before any next phase begins.

---

## 2. Official Phase Status Board

**Allowed Status Values:**  
`BLOCKED` | `READY TO START` | `IN PROGRESS` | `TESTING` | `READY FOR REVIEW` | `COMPLETED` | `REJECTED / REQUIRES FIXES`

| Phase | Owner | Responsibility | Gate | Current Status | Handover Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P0** | Devansh | Planning and technical baseline | `G0` | **COMPLETED** | Approved baseline (`docs/reconciliation_and_baseline.md`, `docs/task_dependency_map.md`), `.env.example`, `requirements.txt`, `pytest.ini`. |
| **P1** | Devansh | API integration and raw data extraction | `G1` | **COMPLETED** | OpenF1 2025 client, discovery manifest, atomic raw storage, and reconciliation (`120/120` race endpoints captured, idempotent cache verified). |
| **P2** | Devansh | Transformation, validation and PostgreSQL | `G2` | **COMPLETED** | PostgreSQL 16 (`docker-compose.yml`), `sql/schema.sql`, Pandas ETL, integrity checks, full 2025 dataset loaded (`25 passed` tests). Gate `G2` approved. |
| **P3** | Mansi | SQL analytics | `G3` | **COMPLETED – G3 APPROVED** | Independent QA review & corrections completed (`sql/views.sql`, `sql/queries.sql` Q01–Q26, `src/analytics/`, `docs/query_catalogue.md`). All `43` unit + PostgreSQL integration tests passed. Gate `G3` approved. |
| **P4** | Nilakshi | Streamlit application | `G4` | **READY TO START** | Read `docs/team_execution/P4_NILAKSHI_STREAMLIT_APPLICATION.md` and `docs/query_catalogue.md` before starting. |
| **P5** | Harsh | Final integration, testing and deployment | `G5` | **BLOCKED – WAITING FOR G4** | Cannot start until P4 passes `G4` and `P5_HARSH_FINAL_INTEGRATION_DEPLOYMENT.md` is finalized. |

> **Governance Rule:** Only **Devansh** (Project Coordinator) may approve stage gates (`G0`–`G5`) and transition a phase from `READY FOR REVIEW` to `COMPLETED` (or `REJECTED / REQUIRES FIXES`) and unlock the next owner's phase.

---

## 3. Team Execution Instruction Documents

| Phase | Owner | Instruction Document | Status |
| :--- | :--- | :--- | :--- |
| **P0–P2** | Devansh | `docs/reconciliation_and_baseline.md`, `docs/task_dependency_map.md`, `docs/data_dictionary.md` | Completed |
| **P3** | Mansi | [P3_MANSI_SQL_ANALYTICS.md](P3_MANSI_SQL_ANALYTICS.md) | Completed (`G3` Approved) |
| **P4** | Nilakshi | [P4_NILAKSHI_STREAMLIT_APPLICATION.md](P4_NILAKSHI_STREAMLIT_APPLICATION.md) | **Created & Active** |
| **P5** | Harsh | `docs/team_execution/P5_HARSH_FINAL_INTEGRATION_DEPLOYMENT.md` *(pending)* | Pending creation after Gate `G4` approval |

---

## 4. Strict Sequential Execution & Collision Prevention

1. **Active Owner Rule:** Only **one** implementation owner is active at any point in time (`Devansh → Mansi → Nilakshi → Harsh`). Currently, **Nilakshi (P4)** is the sole active implementation owner.
2. **Module Ownership Boundaries:**
   - **Devansh (`P0`–`P2`):** `src/config.py`, `src/ingestion/`, `src/transformation/`, `src/validation/`, `src/database/`, `sql/schema.sql`, `docker-compose.yml`.
   - **Mansi (`P3`):** `sql/views.sql`, `sql/queries.sql`, `src/analytics/`, P3 tests, and `docs/query_catalogue.md`.
   - **Nilakshi (`P4`):** `app/` (`app/app.py`, `app/pages/`, `app/components/`, `app/data_access/`) and P4 UI/functional tests.
   - **Harsh (`P5`):** End-to-end integration/regression/UAT test suites, performance verification, defect tracking, deployment packaging, and run walkthrough.
3. **Defect Routing:** If a downstream owner discovers a defect in an upstream component, log the defect and escalate it to Devansh / the original component owner; do not silently rewrite another owner's modules.
4. **Contract Freeze:** `sql/schema.sql` (`G2`) and `sql/views.sql` / `src/analytics/contracts.py` (`G3`) are frozen. Any proposed change requires documented justification and explicit approval from Devansh.

---

## 5. Mandatory Phase Completion Protocol (For All AI Agents & Owners)

At the end of every phase, the executing AI agent **MUST**:

1. **Stop implementation** for any subsequent phase.
2. **Run all relevant tests** (phase unit tests, database/integration tests, and regression tests for all prior phases).
3. **Generate a factual test summary** (exact commands run and observed pass/fail counts).
4. **Update this tracker** (`docs/team_execution/PROJECT_PHASE_TRACKER.md`), changing the active phase status to `READY FOR REVIEW` (never `COMPLETED`).
5. **Update the relevant phase task/contract documentation** (e.g., run instructions / known limitations).
6. **List all files created and modified** during the phase.
7. **Document any outstanding issues, edge cases, or limitations.**
8. **Produce a formal handover report** for the next phase and for Devansh's gate review.
9. **Announce clearly:**
   > `YOUR ASSIGNED PHASE IS COMPLETE – READY FOR REVIEW.`
10. **State explicitly:**
    > `STOP: Do not begin the next person's phase. Await approval from Devansh.`

---

## 6. Authoritative Project References

- **Original Assignment Specification:** `F1 Pit Wall Analytics - Final DA Project.pdf`
- **Business Requirements:** `Business Analysis and Requirements.docx` (`APL-BA-001`)
- **System Architecture & Roadmap:** `System Architecture and Implementation Plan.docx` (`APL-TECH-001`)
- **Reconciled Baseline & API Findings:** `docs/reconciliation_and_baseline.md`
- **WBS & Dependency Matrix:** `docs/task_dependency_map.md`
- **PostgreSQL Schema & Data Dictionary:** `sql/schema.sql`, `docs/data_dictionary.md`
- **SQL Views, Queries & Contracts:** `sql/views.sql`, `sql/queries.sql`, `docs/query_catalogue.md`, `src/analytics/`
- **Local Environment Setup:** `.env.example`, `docker-compose.yml`, `requirements.txt`, `pytest.ini`

---

## 7. Handover & Gate Approval Log

| Gate | Transition | Approved By | Date | Evidence Summary |
| :--- | :--- | :--- | :--- | :--- |
| `G0` | `P0 -> P1` | Devansh | 2026-12-04 | Requirements reconciled (`docs/reconciliation_and_baseline.md`), OpenF1 2025 endpoints smoke-tested, baseline structure created. |
| `G1` | `P1 -> P2` | Devansh | 2026-12-04 | `120/120` 2025 Grand Prix race endpoints captured (`data/raw/year=2025/`), idempotent cache rerun verified, `14/14` P0–P1 unit tests passed. |
| `G2` | `P2 -> P3` | Devansh | 2026-12-04 | PostgreSQL 16 (`apexline-postgres` on `127.0.0.1:5433`) healthy, `sql/schema.sql` applied, full 2025 dataset loaded (`0` rejected, `479` results, `821` pit stops, `1,318` stints, `24` weather rows), `25/25` unit + integration tests passed. |
| `G3` | `P3 -> P4` | Devansh (QA Review) | 2026-12-06 | Reviewed PR #1 (`a88a4b5`), rejected/excluded out-of-scope `dashboard/app.py` from open PR #2, corrected SQL defects (`Q04`, `Q08`–`Q26` & `sql/views.sql`), updated `src/analytics/` contracts & `docs/query_catalogue.md`, verified `43/43` unit + PostgreSQL integration tests (`EXPLAIN ANALYZE` `< 3.1 ms` per query), and prepared `P4_NILAKSHI_STREAMLIT_APPLICATION.md`. |
| `G4` | `P4 -> P5` | *Pending* | — | *Awaiting Nilakshi's P4 Streamlit application and Gate G4 review.* |
| `G5` | `P5 -> Release` | *Pending* | — | *Blocked until G4.* |
