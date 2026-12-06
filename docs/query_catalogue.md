# ApexLine - SQL Analytics Query Catalogue

**Owner:** Mansi
**Phase:** P3 - SQL Analytics
**Total Queries:** 26

This catalogue documents the 26 analytical SQL queries implemented in `sql/queries.sql`.

| Query ID | Query Name | Category |
|---|---|---|
| Q01 | Grand Prix Calendar | Calendar and Circuit Analytics |
| Q02 | Circuit Types | Calendar and Circuit Analytics |
| Q03 | Sprint Weekends | Calendar and Circuit Analytics |
| Q04 | Sessions Per Grand Prix | Calendar and Circuit Analytics |
| Q05 | Countries Hosting Multiple Grand Prix | Calendar and Circuit Analytics |
| Q06 | Longest Recorded Grand Prix Race Session | Calendar and Circuit Analytics |
| Q07 | Days Since Previous Grand Prix | Calendar and Circuit Analytics |
| Q08 | Grand Prix Winners | Driver and Team Performance |
| Q09 | Total Race Wins Per Driver | Driver and Team Performance |
| Q10 | Podium Finishes Per Team | Driver and Team Performance |
| Q11 | Drivers with DNF, DNS or DSQ | Driver and Team Performance |
| Q12 | DNF, DNS and DSQ Summary | Driver and Team Performance |
| Q13 | Drivers Representing Multiple Teams | Driver and Team Performance |
| Q14 | Average Classified Finishing Position | Driver and Team Performance |
| Q15 | Team Top-10 Finishes | Driver and Team Performance |
| Q16 | Fastest Stationary Pit Stops | Pit Stop and Tyre Analytics |
| Q17 | Average Pit Stop Duration by Team | Pit Stop and Tyre Analytics |
| Q18 | Pit Stops Per Grand Prix | Pit Stop and Tyre Analytics |
| Q19 | Tyre Compounds and Valid Stint Laps | Pit Stop and Tyre Analytics |
| Q20 | Longest Valid Tyre Stints | Pit Stop and Tyre Analytics |
| Q21 | Observational Tyre Strategy Comparison | Pit Stop and Tyre Analytics |
| Q22 | Winner's Opening Tyre Compound | Pit Stop and Tyre Analytics |
| Q23 | Hottest Grand Prix Races | Weather Analytics |
| Q24 | Wet Races and Pit Stop Counts | Weather Analytics |
| Q25 | Wet vs Dry Race Pit Stop Comparison | Weather Analytics |
| Q26 | Races by Track Temperature Band | Weather Analytics |

## Execution

Queries are executed through `src/analytics/query_runner.py`.
Results can be exported to CSV using `src/analytics/report_generator.py`.

## Validation Status

- All 26 queries passed PostgreSQL EXPLAIN syntax validation.
- All 26 queries executed successfully against the loaded 2025 F1 dataset through the Python report generator.
- All 26 query result CSV files were generated.
- P3 analytics unit and integration tests passed.
- Full project regression suite: 65 passed, 0 failed (10.83 seconds).
- PostgreSQL integration tests, including the P2 full-load and idempotent rerun test, passed.

## P4 UI Data Contracts Delivered in P3

The following reusable Python contracts expose analytics data for the five planned UI modules. These are data-access contracts only; Streamlit UI implementation is outside Mansi's P3 scope.

### 1. Season Dashboard

| Function | Parameter | Output |
|---|---|---|
| `get_season_summary` | `year=2025` | Race count, unique winners, pit-stop metrics and fastest stop |
| `get_season_winners` | `year=2025` | Grand Prix winners |

### 2. Race Explorer

| Function | Parameter | Output |
|---|---|---|
| `get_race_selector` | `year=2025` | Available Grand Prix races |
| `get_race_classification` | `session_key` | Race classification |
| `get_race_pit_stops` | `session_key` | Race pit-stop records |
| `get_race_weather` | `session_key` | Race weather information |
| `get_race_tyre_stints` | `session_key` | Race tyre-stint information |

### 3. Driver Profile

| Function | Parameter | Output |
|---|---|---|
| `get_driver_selector` | None | Available drivers |
| `get_driver_kpis` | `driver_number`, `year=2025` | Wins, podiums, DNFs, average classified position and races entered |
| `get_driver_race_history` | `driver_number`, `year=2025` | Driver race history |

### 4. Team Comparison

| Function | Parameter | Output |
|---|---|---|
| `get_team_comparison` | `year=2025` | Podiums, top-10 finishes, points, DNFs and measured pit-stop metrics by team |

### 5. Pit Wall Leaderboards

| Function | Parameters | Output |
|---|---|---|
| `get_fastest_stationary_stops` | `limit=10`, optional `session_key`, `driver_number`, `team_name` | Fastest measured stationary stops |
| `get_longest_valid_stints` | `limit=10`, optional `session_key`, `driver_number`, `team_name`, `compound` | Longest valid tyre stints |
| `get_pit_stops_per_race` | `limit=10`, optional `session_key`, `driver_number`, `team_name` | Pit-stop record counts by race |

## Data and NULL Handling

- Grand Prix race analytics exclude cancelled sessions, cancelled meetings and testing meetings.
- Stationary pit-stop duration is kept separate from pit-lane duration.
- Unmeasured stationary durations remain NULL and are not converted to zero.
- Tyre stint lengths are calculated only for valid lap ranges.
- Team top-10 finishes are calculated separately from championship points.
- Wet/dry and tyre strategy comparisons are observational, not causal claims.
- Pit Wall filters use parameterized SQL queries.

## P3 Test Evidence

- Analytics unit tests: 12 passed.
- P3 analytics integration tests: 28 passed.
- Combined P3 test run: 40 passed.
- All 26 analytics queries executed successfully against the configured PostgreSQL database.
- All five UI contract groups passed their current automated tests.

## Outstanding Validation

The configured PostgreSQL database currently has no 2025 source records. Therefore:

- Actual 2025 race-result reconciliation is pending.
- Expected baseline record counts have not yet been verified.
- Business-level correctness of query outputs remains pending the 2025 dataset or database backup from the project owner.
- P3 is awaiting real-data validation and formal G3 review.

