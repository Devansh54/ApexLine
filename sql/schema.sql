-- ApexLine PostgreSQL Schema (Phase P2 - Data Foundation)
-- Target Engine: PostgreSQL 16

CREATE TABLE IF NOT EXISTS meetings (
    meeting_key BIGINT PRIMARY KEY,
    meeting_name VARCHAR(150) NOT NULL,
    meeting_official_name VARCHAR(255) NULL,
    country_name VARCHAR(100) NOT NULL,
    country_code CHAR(3) NOT NULL,
    location VARCHAR(100) NOT NULL,
    circuit_key BIGINT NULL,
    circuit_short_name VARCHAR(100) NOT NULL,
    circuit_type VARCHAR(50) NULL,
    date_start TIMESTAMPTZ NOT NULL,
    date_end TIMESTAMPTZ NULL,
    year INT NOT NULL,
    is_cancelled BOOLEAN NOT NULL DEFAULT FALSE,
    is_testing BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS sessions (
    session_key BIGINT PRIMARY KEY,
    meeting_key BIGINT NOT NULL REFERENCES meetings (meeting_key),
    session_name VARCHAR(50) NOT NULL,
    session_type VARCHAR(50) NOT NULL,
    date_start TIMESTAMPTZ NOT NULL,
    date_end TIMESTAMPTZ NOT NULL,
    is_cancelled BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS drivers (
    driver_number INT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    name_acronym CHAR(3) NOT NULL,
    broadcast_name VARCHAR(100) NULL,
    headshot_url TEXT NULL
);

CREATE TABLE IF NOT EXISTS teams (
    team_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    team_name VARCHAR(100) NOT NULL UNIQUE,
    default_colour CHAR(6) NULL
);

CREATE TABLE IF NOT EXISTS session_driver_entries (
    session_key BIGINT NOT NULL REFERENCES sessions (session_key),
    driver_number INT NOT NULL REFERENCES drivers (driver_number),
    team_id INT NOT NULL REFERENCES teams (team_id),
    team_colour_at_session CHAR(6) NULL,
    PRIMARY KEY (session_key, driver_number)
);

CREATE TABLE IF NOT EXISTS race_results (
    session_key BIGINT NOT NULL,
    driver_number INT NOT NULL,
    position INT NULL,
    number_of_laps INT NULL,
    points NUMERIC(5, 1) NULL,
    duration_seconds NUMERIC(12, 3) NULL,
    gap_to_leader_raw TEXT NULL,
    gap_to_leader_seconds NUMERIC(12, 3) NULL,
    dnf BOOLEAN NOT NULL DEFAULT FALSE,
    dns BOOLEAN NOT NULL DEFAULT FALSE,
    dsq BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (session_key, driver_number),
    FOREIGN KEY (session_key, driver_number)
        REFERENCES session_driver_entries (session_key, driver_number)
);

CREATE TABLE IF NOT EXISTS pit_stops (
    pit_stop_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_key BIGINT NOT NULL,
    driver_number INT NOT NULL,
    lap_number INT NOT NULL,
    date_utc TIMESTAMPTZ NOT NULL,
    lane_duration_seconds NUMERIC(10, 3) NULL,
    stop_duration_seconds NUMERIC(10, 3) NULL,
    FOREIGN KEY (session_key, driver_number)
        REFERENCES session_driver_entries (session_key, driver_number),
    CONSTRAINT uq_pit_stops_natural UNIQUE (session_key, driver_number, lap_number, date_utc)
);

CREATE TABLE IF NOT EXISTS tyre_stints (
    session_key BIGINT NOT NULL,
    driver_number INT NOT NULL,
    stint_number INT NOT NULL,
    compound VARCHAR(20) NULL,
    lap_start INT NULL,
    lap_end INT NULL,
    tyre_age_at_start INT NULL,
    is_valid_lap_range BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (session_key, driver_number, stint_number),
    FOREIGN KEY (session_key, driver_number)
        REFERENCES session_driver_entries (session_key, driver_number)
);

CREATE TABLE IF NOT EXISTS race_weather_summary (
    session_key BIGINT PRIMARY KEY REFERENCES sessions (session_key),
    avg_air_temp NUMERIC(5, 2) NOT NULL,
    avg_track_temp NUMERIC(5, 2) NOT NULL,
    max_track_temp NUMERIC(5, 2) NOT NULL,
    avg_humidity NUMERIC(5, 2) NOT NULL,
    had_rain BOOLEAN NOT NULL,
    observation_count INT NOT NULL,
    first_observation_utc TIMESTAMPTZ NOT NULL,
    last_observation_utc TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS ingestion_runs (
    run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    batch_id VARCHAR(64) NOT NULL,
    stage VARCHAR(32) NOT NULL,
    entity_name VARCHAR(64) NOT NULL,
    session_key BIGINT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ NOT NULL,
    status VARCHAR(20) NOT NULL,
    row_count INT NOT NULL DEFAULT 0,
    rejected_count INT NOT NULL DEFAULT 0,
    error_message TEXT NULL
);

CREATE INDEX IF NOT EXISTS idx_sessions_meeting_key ON sessions (meeting_key);
CREATE INDEX IF NOT EXISTS idx_sessions_name_type ON sessions (session_name, session_type);
CREATE INDEX IF NOT EXISTS idx_session_driver_entries_team_id ON session_driver_entries (team_id);
CREATE INDEX IF NOT EXISTS idx_race_results_session_key ON race_results (session_key);
CREATE INDEX IF NOT EXISTS idx_race_results_driver_number ON race_results (driver_number);
CREATE INDEX IF NOT EXISTS idx_pit_stops_session_driver ON pit_stops (session_key, driver_number);
CREATE INDEX IF NOT EXISTS idx_tyre_stints_session_driver ON tyre_stints (session_key, driver_number);
CREATE INDEX IF NOT EXISTS idx_ingestion_runs_batch_id ON ingestion_runs (batch_id);
