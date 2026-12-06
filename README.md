# ApexLine - F1 Pit Wall Analytics

An end-to-end Formula 1 analytics platform built using Python, OpenF1 API, Pandas, PostgreSQL, SQL, Streamlit and Plotly.

## Project Overview

ApexLine analyses 2025 Formula 1 race data to understand driver performance, team performance, pit stops, tyre strategies and weather conditions.

## Technology Stack

- Python and Pandas
- OpenF1 REST API
- PostgreSQL and SQLAlchemy
- SQL Analytics
- Streamlit and Plotly
- Pytest
- Git and GitHub

## Dashboard Modules

1. Season Dashboard
2. Race Explorer
3. Driver Profile
4. Team Comparison
5. Pit Wall Leaderboards

## Project Pipeline

1. P1 - Data Extraction
2. P2 - Transformation and Database Loading
3. P3 - SQL Analytics (26 queries)
4. P4 - Streamlit Dashboard

## Run Dashboard

`powershell
python -m streamlit run dashboard/app.py
`

## Run Tests

`powershell
python -m pytest tests/unit/test_analytics.py tests/integration/test_analytics_p3.py -v
`

## Validation

- P1: 120 of 120 endpoint operations succeeded.
- P2: Zero rejected records.
- P3: 40 tests passed.
- P4: Five dashboard sections implemented.

Repository: https://github.com/Devansh54/ApexLine
