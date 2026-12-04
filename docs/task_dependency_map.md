# ApexLine — Task Dependency Map & Sequential Ownership

**Delivery Model:** Incremental SDLC with formal stage gates (`G0`–`G5`)  
**Mandatory Ownership Sequence:** **Devansh → Mansi → Nilakshi → Harsh**

Only one primary implementation owner modifies active deliverables per phase. Dependent phases begin only after the preceding phase passes all tests, updates documentation, and clears its handover gate.

---

## 1. Phase & WBS Dependency Matrix

| Phase | Gate | WBS ID | Task | Primary Owner | Prerequisite / Dependency | Authoritative Output Location |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **P0** | **G0** | `WBS-01` | Requirements reconciliation, MVP freeze & architecture baseline | Devansh | None | `docs/reconciliation_and_baseline.md`, `docs/task_dependency_map.md`, `.env.example`, `requirements.txt` |
| **P0** | **G0** | `WBS-02` | OpenF1 2025 API smoke tests & endpoint field mapping | Devansh | `WBS-01` | Verified field contract in `docs/reconciliation_and_baseline.md` & `tests/fixtures/` |
| **P1** | **G1** | `WBS-03` | Meeting & session catalogue extraction + manifest + raw archive | Devansh | `WBS-02` | `src/config.py`, `src/ingestion/client.py`, `src/ingestion/discovery.py`, `src/ingestion/storage.py` |
| **P1** | **G1** | `WBS-04` | Race-session extraction (`drivers`, `session_result`, `pit`, `stints`, `weather`) + reconciliation | Devansh | `WBS-03` | `src/ingestion/extractor.py`, `data/raw/` (git-ignored), `tests/unit/` |
| **P2** | **G2** | `WBS-05` | Pandas transformation, normalization, session-driver-team mapping & validation | Devansh | `WBS-03`, `WBS-04` (G1) | `src/transformation/`, `src/validation/` |
| **P2** | **G2** | `WBS-06` | PostgreSQL schema, constraints, indexes, idempotent loader & data dictionary | Devansh | `WBS-05` + PostgreSQL instance | `sql/schema.sql`, `src/database/`, `tests/integration/`, DB handover pack |
| **P3** | **G3** | `WBS-07` | SQL analytics package (`Q-01`–`Q-26`), views, query contracts & metric fixtures | Mansi | `WBS-06` accepted (G2) | `sql/views.sql`, `sql/queries.sql`, `src/analytics/` |
| **P4** | **G4** | `WBS-08` | Streamlit database access layer & 5-page navigation framework | Nilakshi | `WBS-07` accepted (G3) | `app/app.py`, `app/data_access/` |
| **P4** | **G4** | `WBS-09` | Five analytical pages (`Season Dashboard`, `Race Explorer`, `Driver Profile`, `Team Comparison`, `Pit Wall Leaderboards`) & UI tests | Nilakshi | `WBS-08` | `app/pages/`, `app/components/` |
| **P5** | **G5** | `WBS-10` | System integration testing, full regression suite, performance & UAT | Harsh | `WBS-09` accepted (G4) | `tests/integration/`, `tests/regression/`, defect log & UAT report |
| **P5** | **G5** | `WBS-11` | Deployment configuration & clean-environment run guide | Harsh | `WBS-10` | Deployment config, `README.md` run walkthrough |
| **P5** | **G5** | `WBS-12` | Final release acceptance & repository handover | Harsh + Devansh approval | `WBS-11` | Release checklist & tagged MVP release |

---

## 2. Handover & Collision-Prevention Rules

1. **Single Active Owner:** Mansi does not write SQL analytics files until Devansh hands over the accepted PostgreSQL database (`G2`). Nilakshi does not build Streamlit pages until Mansi's SQL contract is approved (`G3`). Harsh leads release QA/deployment after Nilakshi's application handover (`G4`).
2. **Defect Routing:** Defects found after handover are returned to the component's original owner (`Devansh` for ingestion/ETL/DB, `Mansi` for SQL metrics, `Nilakshi` for Streamlit UI) while Harsh coordinates release retesting.
3. **Contract Freeze:** Schema (`sql/schema.sql`) and query contracts (`sql/queries.sql` / `sql/views.sql`) are frozen at `G2` and `G3` respectively; changes require an explicit change-impact review approved by Devansh.
