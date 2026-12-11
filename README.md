# ApexLine — Formula 1 2025 Pit Wall Analytics Platform

An end-to-end Formula 1 data analytics platform covering the complete **2025 Formula 1 season**. ApexLine ingests historical race data from the OpenF1 REST API, normalizes and validates it with Python and Pandas, stores it in a relational PostgreSQL 16 database, exposes 26 verified SQL analytical queries and 5 views, and visualizes race insights through an interactive five-page Streamlit and Plotly application.

---

## Architecture & Data Flow

```text
OpenF1 API (2025 Historical)
   │  src/ingestion/ (rate-limited client, session manifest, raw JSON snapshots)
   ▼
Pandas ETL & Validation
   │  src/transformation/ + src/validation/ (UTC timestamps, NULL-safe types, session-team bridge)
   ▼
PostgreSQL 16 (Docker: apexline-postgres)
   │  sql/schema.sql + src/database/pipeline.py (10 normalized tables, PK/FK/unique constraints)
   ▼
SQL Analytics Layer
   │  sql/views.sql (5 views) + sql/queries.sql (Q01–Q26) + src/analytics/contracts.py (14 contracts)
   ▼
Streamlit + Plotly Application
      app/main.py (cached PostgreSQL reads only — zero live OpenF1 API calls)
```

---

## Application Features (5 Pages)

1. **Season Dashboard (`app/pages/season_dashboard.py`):** Season KPIs (24 GP races, 4 unique winners, stationary pit stops vs. total pit-lane records, fastest stationary box stop) and calendar-ordered winners table and chart.
2. **Race Explorer (`app/pages/race_explorer.py`):** Chronological Grand Prix selector with optional team/driver filters, full race classification, pit-stop duration breakdown, race weather summary (`observation_count`, `had_rain` boolean occurrence), and horizontal compound-coloured tyre strategy timeline.
3. **Driver Profile (`app/pages/driver_profile.py`):** Driver selector with wins, podiums, DNFs, DNS/DSQ counts, average classified position, mid-season team-transfer detection (`#22` Yuki Tsunoda, `#30` Liam Lawson), and round-by-round finishing trend.
4. **Team Comparison (`app/pages/team_comparison.py`):** Multi-team comparison across podiums, top-10 finishes vs. Grand Prix points, reliability (`DNF`/`DNS`/`DSQ`), and average stationary pit-stop times using constructor colours.
5. **Pit Wall Leaderboards (`app/pages/pit_wall.py`):** Filterable leaderboards (by race, team, driver, compound, and Top-N) for fastest stationary stops, longest valid tyre stints, pit stops per race, and observational strategy/weather comparisons (`Q21`, `Q25`, `Q26`).

---

## Screenshots

Captured from the running application with the 2025 dataset loaded.

| Season Dashboard | Race Explorer (Australian GP tyre strategy) |
| :---: | :---: |
| ![Season Dashboard](assets/screenshots/populated/01_season_dashboard.png) | ![Tyre strategy](assets/screenshots/populated/02_race_australia_tyre.png) |
| **Driver Profile (#30 Lawson)** | **Pit Wall: Strategy & Weather Context** |
| ![Driver Profile](assets/screenshots/populated/03_driver_30_lawson.png) | ![Pit Wall](assets/screenshots/populated/05_pit_wall_strategy.png) |

---

## Technology Stack

- **Language & Data Processing:** Python 3.12, Pandas, `requests`, `python-dotenv`
- **Database:** PostgreSQL 16 (Docker Compose), SQLAlchemy 2, `psycopg` 3
- **Analytics & Visualization:** PostgreSQL Views/SQL, Streamlit, Plotly
- **Testing:** `pytest`, Streamlit `AppTest`

---

## Quick Start (Local Reproducible Setup)

### 1. Prerequisites
- Python 3.12+
- Docker Desktop (running)

### 2. Configure Environment
```powershell
Copy-Item .env.example .env
# Edit .env and set DB_PASSWORD (and matching URL-encoded password in DATABASE_URL)
```

### 3. Install Dependencies & Start PostgreSQL 16
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c constraints.txt
docker compose up -d --wait
```
> Use `-c constraints.txt` for the verified reproducible Python 3.12 dependency set (`DEF-007`), or omit `-c constraints.txt` to resolve compatible versions from `requirements.txt`.

### 4. Extract Raw 2025 Data & Load PostgreSQL
```powershell
# Captures 2025 meetings, sessions, and 120/120 Grand Prix endpoints to data/raw/ (git-ignored)
python -m src.ingestion.extractor

# Transforms, validates, creates schema, loads tables, and applies sql/views.sql automatically
python -m src.database.pipeline

# Optional read-only check of table counts and views against the 2025 audit figures
python scripts/verify_2025_load.py
```

### 5. Launch the Streamlit Application
```powershell
streamlit run app/main.py
# Or equivalently:
python -m streamlit run app/main.py
```

> Both launch commands work from the repository root (`DEF-010` resolved in `app/main.py`).

**Linux / macOS:** use `cp .env.example .env` and `source .venv/bin/activate` in place of the PowerShell equivalents.

**Without Docker:** create a PostgreSQL 16 database named `apexline` (the integration tests require this name), set `DATABASE_URL` in `.env`, then run the same `pip install`, pipeline, verifier and Streamlit commands.

Environment variables, health checks, hosted-deployment configuration (not deployed) and recovery steps are in the [Deployment & Operations Guide](docs/DEPLOYMENT_GUIDE.md).

---

## Running Tests

```powershell
# Offline unit and mocked UI tests
pytest tests/unit

# Full suite (requires running disposable/local PostgreSQL with 2025 dataset loaded; 78 tests total)
python -m pytest
```

---

## Key Documentation & Governance

- [Project Phase Tracker](docs/team_execution/PROJECT_PHASE_TRACKER.md)
- [Reconciliation & Technical Baseline](docs/reconciliation_and_baseline.md)
- [Data Dictionary](docs/data_dictionary.md)
- [SQL Query Catalogue (`Q01`–`Q26` & 14 Contracts)](docs/query_catalogue.md)
- [Deployment & Operations Guide](docs/DEPLOYMENT_GUIDE.md)
- [Final Acceptance Report & Traceability Matrix](docs/qa/FINAL_ACCEPTANCE_REPORT.md)
- [Docker Fresh-Clone Verification Procedure](docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md)
- [Human UAT Reviewer Pack](docs/qa/UAT_REVIEWER_PACK.md)
- [E2E, Regression, UAT & Performance Report](docs/qa/E2E_AND_UAT_REPORT.md)
- [Defect Log](docs/qa/DEFECT_LOG.md) & [Resolved Issues](APEXLINE_ISSUES.md)

---

## Known Limitations & Attribution

- **Scope:** Historical **2025 Formula 1 Grand Prix** season only (Sprint sessions are preserved in `sessions` but excluded from GP race results).
- **Source Data:** Powered by the unofficial [OpenF1 API](https://openf1.org/docs) (not affiliated with Formula 1).
- **Data Quality:** Pit-lane drive-throughs (`stop_duration_seconds IS NULL`) are excluded from stationary box-stop rankings; 9 source tyre stints with `lap_end < lap_start` are preserved with `is_valid_lap_range = FALSE` and excluded from stint-length calculations.
- **Observational Caveat:** Strategy stop-count (`Q21`) and wet/dry weather (`Q25`, `Q26`) comparisons are observational summaries and do not establish causality.
