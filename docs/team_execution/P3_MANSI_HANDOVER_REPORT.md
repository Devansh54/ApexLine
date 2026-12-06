# P3 ? Mansi SQL Analytics Handover Report

**Project:** ApexLine ? F1 Pit Wall Analytics  
**Phase:** P3 ? SQL Analytics  
**Owner:** Mansi  
**Gate:** G3  
**Reviewer and approver:** Devansh  
**Handover status:** READY FOR REVIEW  
**Date:** 6 December 2026

---

## 1. Contribution Summary

P3 SQL analytics implementation has been completed and is submitted for G3 review.

The contribution includes:
- 26 SQL analytical queries (Q01?Q26).
- 5 reusable PostgreSQL analytical views.
- 14 Python data contracts for dashboard consumption.
- Query execution and CSV report generation.
- Query catalogue and validation documentation.
- Unit and integration test coverage.

## 2. Main Deliverables

| Deliverable | Location |
|---|---|
| SQL views | `sql/views.sql` |
| SQL queries | `sql/queries.sql` |
| Query runner | `src/analytics/query_runner.py` |
| Report generator | `src/analytics/report_generator.py` |
| Python contracts | `src/analytics/contracts.py` |
| Query catalogue | `docs/query_catalogue.md` |
| Unit tests | `tests/unit/test_analytics.py` |
| Integration tests | `tests/integration/test_analytics_p3.py` |

## 3. Validation and Test Evidence

- All 26 analytical queries executed successfully against the loaded 2025 dataset.
- Five analytical views were implemented.
- Fourteen Python data contracts were implemented.
- Full regression command: `python -m pytest -v`
- Full regression result: **65 passed, 0 failed**.
- P3-specific unit and integration tests previously passed: 40 passed.
- Query result CSV files were generated for Q01?Q26.
- `docs/query_catalogue.md` records the validation results.

## 4. Dataset and Data Quality Notes

P1 extraction completed with 120 successful endpoint calls and zero failures.

P2 transformation and database loading completed with:
- Zero rejected records.
- Eleven recorded anomaly observations.
- Successful validation.

Nine tyre stints with invalid lap ranges were retained with validation flags. Invalid ranges are excluded from valid stint analytics.

Repeated driver and team natural keys were deduplicated into the expected dimension records.

## 5. Additional Work

An interactive Streamlit dashboard was also developed in `dashboard/app.py` and visually tested.

This is disclosed as additional work beyond the formal P3 SQL analytics scope. The official P4 phase remains assigned to Nilakshi and is not claimed as completed or approved by this report.

The README was also expanded with project setup, architecture, dashboard and validation information.

## 6. GitHub Contribution

The P3 analytics, dashboard and README work has been committed and pushed to the project branch.

The final documentation and handover report are being prepared for submission through the existing pull request.

## 7. Outstanding Items

1. Devansh to review the P3 implementation and evidence.
2. Devansh to approve or reject Gate G3.
3. P4 remains blocked until G3 approval.
4. No P4 or P5 phase transition is requested by this report.

## 8. Handover Declaration

I, Mansi, submit the P3 SQL Analytics contribution as READY FOR REVIEW.

The implementation and regression testing evidence are documented above. Formal phase completion remains subject to the project coordinator's G3 review and approval.
