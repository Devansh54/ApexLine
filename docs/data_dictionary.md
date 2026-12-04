# ApexLine — Data Dictionary & PostgreSQL Schema Contract (P2 Handover)

**Database Engine:** PostgreSQL 16 (`sql/schema.sql`)  
**Scope:** 2025 Formula 1 Season (25 Meetings, 123 Sessions, 24 Grand Prix Race datasets)

---

## Core Tables

| Table | Primary Key | Foreign Keys | Purpose & Key Rules |
| :--- | :--- | :--- | :--- |
| `meetings` | `meeting_key` (`BIGINT`) | — | All 2025 meetings (`is_testing=TRUE` for Pre-Season Testing; `is_cancelled` preserved). |
| `sessions` | `session_key` (`BIGINT`) | `meeting_key -> meetings` | All 123 sessions (Practice, Qualifying, Sprint, Race). Filter GP races by `session_name = 'Race' AND session_type = 'Race' AND NOT is_cancelled`. |
| `drivers` | `driver_number` (`INT`) | — | Season-scoped driver metadata (`full_name`, `first_name`, `last_name`, `name_acronym`, `broadcast_name`, `headshot_url`). |
| `teams` | `team_id` (`INT IDENTITY`) | — | Unique constructors (`team_name UNIQUE`, `default_colour` 6-char RGB hex). |
| `session_driver_entries` | `(session_key, driver_number)` | `session_key -> sessions`, `driver_number -> drivers`, `team_id -> teams` | **Authoritative session-level team mapping.** Captures mid-season driver team transfers cleanly. |
| `race_results` | `(session_key, driver_number)` | `(session_key, driver_number) -> session_driver_entries` | Grand Prix Race classifications only (Sprint sessions excluded). Includes nullable `position`, `number_of_laps`, `points`, `duration_seconds`, `gap_to_leader_raw`, `gap_to_leader_seconds`, and `dnf`/`dns`/`dsq` flags. |
| `pit_stops` | `pit_stop_id` (`BIGINT IDENTITY`) | `(session_key, driver_number) -> session_driver_entries` | Unique natural constraint `(session_key, driver_number, lap_number, date_utc)`. Separates pit-lane transit (`lane_duration_seconds`) from stationary box time (`stop_duration_seconds`, nullable for drive-throughs). |
| `tyre_stints` | `(session_key, driver_number, stint_number)` | `(session_key, driver_number) -> session_driver_entries` | Compound, `lap_start`, `lap_end`, `tyre_age_at_start`, and `is_valid_lap_range` (`FALSE` when bounds are null or `lap_end < lap_start`). |
| `race_weather_summary` | `session_key` (`BIGINT`) | `session_key -> sessions` | One summary row per Race session (`avg_air_temp`, `avg_track_temp`, `max_track_temp`, `avg_humidity`, `had_rain` boolean, `observation_count`, `first_observation_utc`, `last_observation_utc`). |
| `ingestion_runs` | `run_id` (`BIGINT IDENTITY`) | — | Operational audit log recording P2 batch loads, row counts, and status. |
