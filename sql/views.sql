-- ApexLine P3: Reusable Grand Prix Race Sessions
-- Owner: Mansi
-- Purpose: Exclude testing, cancelled meetings and non-race sessions.

CREATE OR REPLACE VIEW v_gp_race_sessions AS
SELECT
    s.session_key,
    s.meeting_key,
    m.meeting_name,
    m.year,
    m.country_name,
    m.location,
    m.circuit_short_name,
    m.circuit_type,
    s.date_start AS race_start,
    s.date_end AS race_end
FROM sessions AS s
INNER JOIN meetings AS m
    ON m.meeting_key = s.meeting_key
WHERE
    s.session_name = 'Race'
    AND s.session_type = 'Race'
    AND s.is_cancelled = FALSE
    AND m.is_cancelled = FALSE
    AND m.is_testing = FALSE;

-- P3 View 2: Race Results with Driver and Team Details

CREATE OR REPLACE VIEW v_race_results_analytics AS
SELECT
    r.session_key,
    v.meeting_key,
    v.year,
    v.meeting_name,
    v.country_name,
    v.circuit_short_name,
    v.race_start,
    r.driver_number,
    d.full_name AS driver_name,
    d.name_acronym,
    e.team_id,
    t.team_name,
    r.position,
    r.number_of_laps,
    r.points,
    r.duration_seconds,
    r.gap_to_leader_raw,
    r.gap_to_leader_seconds,
    r.dnf,
    r.dns,
    r.dsq
FROM race_results AS r
INNER JOIN v_gp_race_sessions AS v
    ON v.session_key = r.session_key
INNER JOIN drivers AS d
    ON d.driver_number = r.driver_number
INNER JOIN session_driver_entries AS e
    ON e.session_key = r.session_key
    AND e.driver_number = r.driver_number
INNER JOIN teams AS t
    ON t.team_id = e.team_id;


-- P3 View 3: Grand Prix Pit Stop Analytics

CREATE OR REPLACE VIEW v_pit_stops_analytics AS
SELECT
    p.pit_stop_id,
    p.session_key,
    v.meeting_key,
    v.year,
    v.meeting_name,
    v.country_name,
    v.circuit_short_name,
    p.driver_number,
    d.full_name AS driver_name,
    e.team_id,
    t.team_name,
    p.lap_number,
    p.date_utc,
    p.stop_duration_seconds,
    p.lane_duration_seconds
FROM pit_stops AS p
INNER JOIN v_gp_race_sessions AS v
    ON v.session_key = p.session_key
INNER JOIN drivers AS d
    ON d.driver_number = p.driver_number
INNER JOIN session_driver_entries AS e
    ON e.session_key = p.session_key
    AND e.driver_number = p.driver_number
INNER JOIN teams AS t
    ON t.team_id = e.team_id;


-- P3 View 4: Grand Prix Tyre Stint Analytics

CREATE OR REPLACE VIEW v_tyre_stints_analytics AS
SELECT
    ts.session_key,
    v.meeting_key,
    v.year,
    v.meeting_name,
    v.country_name,
    v.circuit_short_name,
    ts.driver_number,
    d.full_name AS driver_name,
    e.team_id,
    t.team_name,
    ts.stint_number,
    ts.compound,
    ts.lap_start,
    ts.lap_end,
    CASE
        WHEN ts.lap_start IS NOT NULL
         AND ts.lap_end IS NOT NULL
         AND ts.lap_end >= ts.lap_start
        THEN ts.lap_end - ts.lap_start + 1
        ELSE NULL
    END AS stint_laps,
    ts.tyre_age_at_start,
    ts.is_valid_lap_range
FROM tyre_stints AS ts
INNER JOIN v_gp_race_sessions AS v
    ON v.session_key = ts.session_key
INNER JOIN drivers AS d
    ON d.driver_number = ts.driver_number
INNER JOIN session_driver_entries AS e
    ON e.session_key = ts.session_key
    AND e.driver_number = ts.driver_number
INNER JOIN teams AS t
    ON t.team_id = e.team_id;


-- P3 View 5: Grand Prix Weather Analytics

CREATE OR REPLACE VIEW v_race_weather_analytics AS
SELECT
    w.session_key,
    v.meeting_key,
    v.year,
    v.meeting_name,
    v.country_name,
    v.circuit_short_name,
    v.race_start,
    w.avg_air_temp,
    w.avg_track_temp,
    w.max_track_temp,
    w.avg_humidity,
    w.had_rain,
    w.observation_count,
    w.first_observation_utc,
    w.last_observation_utc,
    CASE
        WHEN w.avg_track_temp < 30 THEN 'Below 30'
        WHEN w.avg_track_temp <= 40 THEN '30 to 40'
        ELSE 'Above 40'
    END AS track_temperature_band
FROM race_weather_summary AS w
INNER JOIN v_gp_race_sessions AS v
    ON v.session_key = w.session_key;

