-- ApexLine P3: SQL Analytics Queries (Q01-Q26)
-- Owner: Mansi (Reviewed & Corrected at Gate G3)
-- Note: Parameterized queries Q04 and Q14 support bound parameters (:meeting_name / :driver_number)
--       with sensible defaults when executed via src/analytics/query_runner.py.

-- Q01: Grand Prix Calendar
SELECT
    round_number,
    meeting_key,
    year,
    meeting_name,
    country_name,
    country_code,
    location,
    circuit_short_name,
    circuit_type,
    race_start,
    race_end
FROM v_gp_race_sessions
ORDER BY year, race_start, session_key;


-- Q02: Race Weekends by Circuit Type
SELECT
    COALESCE(NULLIF(TRIM(m.circuit_type), ''), 'Unknown') AS circuit_type,
    COUNT(DISTINCT m.meeting_key) AS weekend_count
FROM meetings AS m
WHERE
    m.is_testing = FALSE
    AND m.is_cancelled = FALSE
GROUP BY COALESCE(NULLIF(TRIM(m.circuit_type), ''), 'Unknown')
ORDER BY weekend_count DESC, circuit_type ASC;


-- Q03: Sprint Weekends
SELECT DISTINCT
    v.meeting_key,
    v.year,
    v.meeting_name,
    v.country_name,
    v.circuit_short_name,
    s.session_key AS sprint_session_key,
    s.date_start AS sprint_date_start
FROM v_gp_race_sessions AS v
INNER JOIN sessions AS s
    ON s.meeting_key = v.meeting_key
WHERE
    s.session_name = 'Sprint'
    AND s.is_cancelled = FALSE
ORDER BY v.year, s.date_start, v.meeting_key;


-- Q04: Sessions of a Specific Meeting
SELECT
    m.meeting_key,
    m.meeting_name,
    m.country_name,
    s.session_key,
    s.session_name,
    s.session_type,
    s.date_start,
    s.date_end,
    ROUND((EXTRACT(EPOCH FROM (s.date_end - s.date_start)) / 60.0)::NUMERIC, 2) AS duration_minutes,
    s.is_cancelled
FROM sessions AS s
INNER JOIN meetings AS m
    ON m.meeting_key = s.meeting_key
WHERE m.meeting_name ILIKE COALESCE(CAST(:meeting_name AS TEXT), 'Monaco Grand Prix')
ORDER BY s.date_start ASC, s.session_key ASC;


-- Q05: Countries Hosting Multiple Grand Prix
SELECT
    m.country_name,
    m.country_code,
    COUNT(DISTINCT m.meeting_key) AS grand_prix_count,
    STRING_AGG(m.meeting_name, ', ' ORDER BY m.date_start) AS meetings_list
FROM meetings AS m
WHERE
    m.is_testing = FALSE
    AND m.is_cancelled = FALSE
GROUP BY m.country_name, m.country_code
HAVING COUNT(DISTINCT m.meeting_key) > 1
ORDER BY grand_prix_count DESC, m.country_name ASC;


-- Q06: Longest Recorded Grand Prix Race Session
SELECT
    session_key,
    meeting_key,
    year,
    meeting_name,
    country_name,
    race_start,
    race_end,
    ROUND((EXTRACT(EPOCH FROM (race_end - race_start)) / 60.0)::NUMERIC, 2) AS duration_minutes
FROM v_gp_race_sessions
WHERE
    race_end IS NOT NULL
    AND race_end >= race_start
ORDER BY duration_minutes DESC, race_start ASC
LIMIT 1;


-- Q07: Days Since Previous Grand Prix
WITH race_calendar AS (
    SELECT
        round_number,
        session_key,
        meeting_key,
        year,
        meeting_name,
        country_name,
        race_start,
        LAG(race_start) OVER (
            PARTITION BY year
            ORDER BY race_start, session_key
        ) AS previous_race_start
    FROM v_gp_race_sessions
)
SELECT
    round_number,
    session_key,
    meeting_key,
    year,
    meeting_name,
    country_name,
    race_start,
    previous_race_start,
    ROUND((EXTRACT(EPOCH FROM (race_start - previous_race_start)) / 86400.0)::NUMERIC, 2) AS days_since_previous_race
FROM race_calendar
ORDER BY year, race_start, session_key;


-- Q08: Grand Prix Winners
SELECT
    round_number,
    session_key,
    meeting_key,
    year,
    meeting_name,
    country_name,
    race_start,
    driver_number,
    driver_name,
    name_acronym,
    team_name,
    team_colour,
    points
FROM v_race_results_analytics
WHERE
    position = 1
    AND dsq = FALSE
ORDER BY year, race_start, session_key;


-- Q09: Total Race Wins Per Driver
SELECT
    driver_number,
    driver_name,
    name_acronym,
    COUNT(*) AS race_wins
FROM v_race_results_analytics
WHERE
    position = 1
    AND dsq = FALSE
GROUP BY driver_number, driver_name, name_acronym
ORDER BY race_wins DESC, driver_name ASC;


-- Q10: Podium Finishes Per Team
SELECT
    t.team_id,
    t.team_name,
    t.default_colour AS team_colour,
    COUNT(*) FILTER (WHERE r.position BETWEEN 1 AND 3 AND r.dsq = FALSE) AS podium_finishes,
    COUNT(*) FILTER (WHERE r.position = 1 AND r.dsq = FALSE) AS wins_count,
    COUNT(*) FILTER (WHERE r.position = 2 AND r.dsq = FALSE) AS second_place_count,
    COUNT(*) FILTER (WHERE r.position = 3 AND r.dsq = FALSE) AS third_place_count
FROM teams AS t
LEFT JOIN v_race_results_analytics AS r
    ON r.team_id = t.team_id
GROUP BY t.team_id, t.team_name, t.default_colour
ORDER BY podium_finishes DESC, wins_count DESC, t.team_name ASC;


-- Q11: DNF Events with Race Name and Team DNF Count
SELECT
    session_key,
    round_number,
    year,
    meeting_name,
    race_start,
    driver_number,
    driver_name,
    team_id,
    team_name,
    number_of_laps,
    dnf,
    dns,
    dsq,
    COUNT(*) OVER (PARTITION BY team_id) AS team_dnf_count
FROM v_race_results_analytics
WHERE dnf = TRUE
ORDER BY team_dnf_count DESC, team_name ASC, round_number ASC, driver_name ASC;


-- Q12: Drivers Representing More Than One Team
SELECT
    driver_number,
    driver_name,
    name_acronym,
    COUNT(DISTINCT team_id) AS team_count,
    STRING_AGG(DISTINCT team_name, ', ' ORDER BY team_name) AS teams,
    COUNT(*) AS races_entered
FROM v_race_results_analytics
GROUP BY driver_number, driver_name, name_acronym
HAVING COUNT(DISTINCT team_id) > 1
ORDER BY team_count DESC, driver_name ASC;


-- Q13: Average Finishing Position (Drivers With >= 10 Classified Races)
SELECT
    driver_number,
    driver_name,
    name_acronym,
    COUNT(*) FILTER (WHERE position IS NOT NULL AND dns = FALSE AND dsq = FALSE) AS classified_races,
    COUNT(*) AS total_races_entered,
    ROUND(
        AVG(position) FILTER (WHERE position IS NOT NULL AND dns = FALSE AND dsq = FALSE)::NUMERIC,
        2
    ) AS average_finish_position,
    MIN(position) FILTER (WHERE position IS NOT NULL AND dns = FALSE AND dsq = FALSE) AS best_finish,
    MAX(position) FILTER (WHERE position IS NOT NULL AND dns = FALSE AND dsq = FALSE) AS worst_finish
FROM v_race_results_analytics
GROUP BY driver_number, driver_name, name_acronym
HAVING COUNT(*) FILTER (WHERE position IS NOT NULL AND dns = FALSE AND dsq = FALSE) >= 10
ORDER BY average_finish_position ASC, driver_name ASC;


-- Q14: Specific Driver Race History
SELECT
    round_number,
    session_key,
    meeting_key,
    year,
    meeting_name,
    country_name,
    race_start,
    driver_number,
    driver_name,
    team_name,
    team_colour,
    position,
    number_of_laps,
    points,
    gap_to_leader_raw,
    dnf,
    dns,
    dsq
FROM v_race_results_analytics
WHERE driver_number = COALESCE(CAST(:driver_number AS INT), 27)
ORDER BY race_start ASC, session_key ASC;


-- Q15: Top-10 Finishes Per Team
SELECT
    t.team_id,
    t.team_name,
    t.default_colour AS team_colour,
    COUNT(*) FILTER (WHERE r.position BETWEEN 1 AND 10 AND r.dsq = FALSE) AS top_10_finishes,
    COALESCE(SUM(r.points) FILTER (WHERE r.dsq = FALSE), 0) AS total_gp_points
FROM teams AS t
LEFT JOIN v_race_results_analytics AS r
    ON r.team_id = t.team_id
GROUP BY t.team_id, t.team_name, t.default_colour
ORDER BY top_10_finishes DESC, total_gp_points DESC, t.team_name ASC;


-- Q16: Fastest Stationary Pit Stops
SELECT
    ROW_NUMBER() OVER (ORDER BY stop_duration_seconds ASC, lane_duration_seconds ASC NULLS LAST, pit_stop_id ASC) AS pit_rank,
    pit_stop_id,
    session_key,
    meeting_name,
    race_start,
    driver_number,
    driver_name,
    team_name,
    team_colour,
    lap_number,
    stop_duration_seconds,
    lane_duration_seconds
FROM v_pit_stops_analytics
WHERE
    stop_duration_seconds IS NOT NULL
    AND stop_duration_seconds > 0
ORDER BY stop_duration_seconds ASC, lane_duration_seconds ASC NULLS LAST, pit_stop_id ASC
LIMIT 10;


-- Q17: Average Stationary Pit Stop Duration by Team and Crew Ranking
SELECT
    RANK() OVER (ORDER BY AVG(p.stop_duration_seconds) ASC) AS crew_rank,
    t.team_id,
    t.team_name,
    t.default_colour AS team_colour,
    COUNT(p.stop_duration_seconds) AS measured_stops,
    ROUND(AVG(p.stop_duration_seconds)::NUMERIC, 3) AS avg_stop_duration_seconds,
    ROUND(MIN(p.stop_duration_seconds)::NUMERIC, 3) AS min_stop_duration_seconds,
    ROUND(AVG(p.lane_duration_seconds)::NUMERIC, 3) AS avg_lane_duration_seconds
FROM teams AS t
INNER JOIN v_pit_stops_analytics AS p
    ON p.team_id = t.team_id
WHERE p.stop_duration_seconds IS NOT NULL
GROUP BY t.team_id, t.team_name, t.default_colour
HAVING COUNT(p.stop_duration_seconds) >= 10
ORDER BY avg_stop_duration_seconds ASC, t.team_name ASC;


-- Q18: Pit Stops Per Grand Prix (Ordered by Most Stops)
SELECT
    v.session_key,
    v.round_number,
    v.meeting_key,
    v.year,
    v.meeting_name,
    v.country_name,
    v.race_start,
    COUNT(p.pit_stop_id) AS total_pit_records,
    COUNT(p.stop_duration_seconds) AS measured_stationary_stops
FROM v_gp_race_sessions AS v
LEFT JOIN v_pit_stops_analytics AS p
    ON p.session_key = v.session_key
GROUP BY v.session_key, v.round_number, v.meeting_key, v.year, v.meeting_name, v.country_name, v.race_start
ORDER BY total_pit_records DESC, measured_stationary_stops DESC, v.race_start ASC;


-- Q19: Most Used Tyre Compound in Each Race
WITH compound_usage AS (
    SELECT
        session_key,
        round_number,
        year,
        meeting_name,
        race_start,
        compound,
        COUNT(*) AS stint_count,
        SUM(stint_laps) AS total_valid_laps
    FROM v_tyre_stints_analytics
    WHERE
        is_valid_lap_range = TRUE
        AND stint_laps IS NOT NULL
        AND compound IS NOT NULL
    GROUP BY session_key, round_number, year, meeting_name, race_start, compound
),
ranked_usage AS (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY session_key
            ORDER BY total_valid_laps DESC, stint_count DESC, compound ASC
        ) AS usage_rank_by_laps,
        RANK() OVER (
            PARTITION BY session_key
            ORDER BY stint_count DESC, total_valid_laps DESC, compound ASC
        ) AS usage_rank_by_stints
    FROM compound_usage
)
SELECT
    round_number,
    session_key,
    year,
    meeting_name,
    compound,
    stint_count,
    total_valid_laps,
    usage_rank_by_laps,
    usage_rank_by_stints
FROM ranked_usage
WHERE usage_rank_by_laps = 1
ORDER BY round_number ASC, compound ASC;


-- Q20: Longest Valid Tyre Stints
SELECT
    RANK() OVER (ORDER BY stint_laps DESC) AS stint_rank,
    session_key,
    meeting_name,
    race_start,
    driver_number,
    driver_name,
    team_name,
    stint_number,
    compound,
    lap_start,
    lap_end,
    stint_laps,
    tyre_age_at_start
FROM v_tyre_stints_analytics
WHERE
    is_valid_lap_range = TRUE
    AND stint_laps IS NOT NULL
ORDER BY stint_laps DESC, race_start ASC, driver_number ASC
LIMIT 10;


-- Q21: Stop-Count Strategy Comparison (1-Stop vs 2-Stop vs 3+-Stop)
WITH driver_race_stops AS (
    SELECT
        r.session_key,
        r.driver_number,
        r.position,
        r.dnf,
        r.dns,
        r.dsq,
        COUNT(p.stop_duration_seconds) AS stationary_stop_count
    FROM v_race_results_analytics AS r
    LEFT JOIN v_pit_stops_analytics AS p
        ON p.session_key = r.session_key
        AND p.driver_number = r.driver_number
    GROUP BY r.session_key, r.driver_number, r.position, r.dnf, r.dns, r.dsq
),
bucketed AS (
    SELECT
        *,
        CASE
            WHEN stationary_stop_count = 0 THEN '0-stop'
            WHEN stationary_stop_count = 1 THEN '1-stop'
            WHEN stationary_stop_count = 2 THEN '2-stop'
            ELSE '3+-stop'
        END AS strategy_group,
        CASE
            WHEN stationary_stop_count = 0 THEN 0
            WHEN stationary_stop_count = 1 THEN 1
            WHEN stationary_stop_count = 2 THEN 2
            ELSE 3
        END AS strategy_order
    FROM driver_race_stops
)
SELECT
    strategy_group,
    COUNT(*) AS total_entries,
    COUNT(*) FILTER (WHERE position IS NOT NULL AND dns = FALSE AND dsq = FALSE) AS classified_count,
    COUNT(*) FILTER (WHERE dnf = TRUE) AS dnf_count,
    ROUND(
        AVG(position) FILTER (WHERE position IS NOT NULL AND dns = FALSE AND dsq = FALSE)::NUMERIC,
        2
    ) AS avg_classified_position
FROM bucketed
GROUP BY strategy_group, strategy_order
ORDER BY strategy_order ASC;


-- Q22: Winner's Opening Tyre Compound
WITH race_winners AS (
    SELECT
        round_number,
        session_key,
        year,
        meeting_name,
        race_start,
        driver_number,
        driver_name,
        team_name
    FROM v_race_results_analytics
    WHERE
        position = 1
        AND dsq = FALSE
)
SELECT
    w.round_number,
    w.session_key,
    w.year,
    w.meeting_name,
    w.race_start,
    w.driver_number,
    w.driver_name,
    w.team_name,
    COALESCE(ts.compound, 'Not Available') AS opening_tyre_compound,
    ts.tyre_age_at_start
FROM race_winners AS w
LEFT JOIN v_tyre_stints_analytics AS ts
    ON ts.session_key = w.session_key
    AND ts.driver_number = w.driver_number
    AND ts.stint_number = 1
ORDER BY w.year, w.race_start, w.session_key;


-- Q23: 5 Hottest Races by Average Track Temperature
SELECT
    ROW_NUMBER() OVER (ORDER BY avg_track_temp DESC, max_track_temp DESC, race_start ASC) AS heat_rank,
    session_key,
    meeting_name,
    year,
    country_name,
    race_start,
    avg_track_temp,
    max_track_temp,
    avg_air_temp,
    avg_humidity,
    observation_count
FROM v_race_weather_analytics
ORDER BY avg_track_temp DESC, max_track_temp DESC, race_start ASC
LIMIT 5;


-- Q24: Wet Races and Pit Stop Counts
SELECT
    w.round_number,
    w.session_key,
    w.meeting_name,
    w.country_name,
    w.year,
    w.race_start,
    w.avg_air_temp,
    w.avg_track_temp,
    w.avg_humidity,
    w.had_rain,
    w.observation_count,
    COUNT(p.pit_stop_id) AS total_pit_records,
    COUNT(p.stop_duration_seconds) AS measured_stationary_stops
FROM v_race_weather_analytics AS w
LEFT JOIN v_pit_stops_analytics AS p
    ON p.session_key = w.session_key
WHERE w.had_rain = TRUE
GROUP BY
    w.round_number,
    w.session_key,
    w.meeting_name,
    w.country_name,
    w.year,
    w.race_start,
    w.avg_air_temp,
    w.avg_track_temp,
    w.avg_humidity,
    w.had_rain,
    w.observation_count
ORDER BY w.race_start ASC, w.session_key ASC;


-- Q25: Wet vs Dry Race Pit Stop Comparison
WITH per_race_pit_weather AS (
    SELECT
        w.session_key,
        CASE
            WHEN w.had_rain = TRUE THEN 'Wet'
            ELSE 'Dry'
        END AS race_condition,
        COUNT(p.pit_stop_id) AS total_pit_records,
        COUNT(p.stop_duration_seconds) AS stationary_stops
    FROM v_race_weather_analytics AS w
    LEFT JOIN v_pit_stops_analytics AS p
        ON p.session_key = w.session_key
    GROUP BY w.session_key, w.had_rain
)
SELECT
    race_condition,
    COUNT(*) AS race_sample_size,
    SUM(total_pit_records) AS total_pit_records,
    ROUND(AVG(total_pit_records)::NUMERIC, 2) AS avg_pit_records_per_race,
    SUM(stationary_stops) AS total_stationary_stops,
    ROUND(AVG(stationary_stops)::NUMERIC, 2) AS avg_stationary_stops_per_race
FROM per_race_pit_weather
GROUP BY race_condition
ORDER BY race_condition DESC;


-- Q26: Pit Stops by Track Temperature Band (CASE)
WITH per_race_temp_pits AS (
    SELECT
        w.session_key,
        w.track_temperature_band,
        CASE w.track_temperature_band
            WHEN 'Below 30°C' THEN 1
            WHEN '30-40°C' THEN 2
            WHEN 'Above 40°C' THEN 3
            ELSE 4
        END AS band_order,
        COUNT(p.pit_stop_id) AS total_pit_records,
        COUNT(p.stop_duration_seconds) AS stationary_stops
    FROM v_race_weather_analytics AS w
    LEFT JOIN v_pit_stops_analytics AS p
        ON p.session_key = w.session_key
    GROUP BY w.session_key, w.track_temperature_band
)
SELECT
    track_temperature_band,
    band_order,
    COUNT(*) AS race_count,
    SUM(total_pit_records) AS total_pit_records,
    ROUND(AVG(total_pit_records)::NUMERIC, 2) AS avg_pit_records_per_race,
    SUM(stationary_stops) AS total_stationary_stops,
    ROUND(AVG(stationary_stops)::NUMERIC, 2) AS avg_stationary_stops_per_race
FROM per_race_temp_pits
GROUP BY track_temperature_band, band_order
ORDER BY band_order ASC;
