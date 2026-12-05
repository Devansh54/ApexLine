-- ApexLine P3: SQL Analytics Queries
-- Owner: Mansi
-- Q01-Q05: Calendar and Circuit Analytics

-- Q01: Grand Prix Calendar
SELECT
    meeting_key,
    year,
    meeting_name,
    country_name,
    circuit_short_name,
    race_start,
    race_end
FROM v_gp_race_sessions
ORDER BY year, race_start;


-- Q02: Circuit Types
SELECT
    circuit_type,
    COUNT(DISTINCT meeting_key) AS grand_prix_count
FROM v_gp_race_sessions
GROUP BY circuit_type
ORDER BY grand_prix_count DESC;


-- Q03: Sprint Weekends
SELECT DISTINCT
    v.meeting_key,
    v.year,
    v.meeting_name,
    v.country_name
FROM v_gp_race_sessions AS v
INNER JOIN sessions AS s
    ON s.meeting_key = v.meeting_key
WHERE
    s.session_name ILIKE '%Sprint%'
    AND s.is_cancelled = FALSE
ORDER BY v.year, v.meeting_name;


-- Q04: Sessions Per Grand Prix
SELECT
    v.meeting_key,
    v.year,
    v.meeting_name,
    COUNT(s.session_key) AS session_count
FROM v_gp_race_sessions AS v
INNER JOIN sessions AS s
    ON s.meeting_key = v.meeting_key
    AND s.is_cancelled = FALSE
GROUP BY
    v.meeting_key,
    v.year,
    v.meeting_name
ORDER BY v.year, v.meeting_name;


-- Q05: Countries Hosting Multiple Grand Prix
SELECT
    country_name,
    COUNT(DISTINCT meeting_key) AS grand_prix_count
FROM v_gp_race_sessions
GROUP BY country_name
HAVING COUNT(DISTINCT meeting_key) > 1
ORDER BY grand_prix_count DESC, country_name;

-- Q06: Longest Recorded Grand Prix Race Session
SELECT
    meeting_key,
    year,
    meeting_name,
    country_name,
    ROUND(
        (EXTRACT(EPOCH FROM (race_end - race_start)) / 60)::NUMERIC,
        2
    ) AS recorded_session_duration_minutes
FROM v_gp_race_sessions
WHERE race_end IS NOT NULL
ORDER BY recorded_session_duration_minutes DESC
LIMIT 1;


-- Q07: Days Since Previous Grand Prix
WITH race_calendar AS (
    SELECT
        meeting_key,
        year,
        meeting_name,
        race_start,
        LAG(race_start) OVER (
            ORDER BY race_start
        ) AS previous_race_start
    FROM v_gp_race_sessions
)
SELECT
    meeting_key,
    year,
    meeting_name,
    race_start,
    previous_race_start,
    ROUND(
        (EXTRACT(EPOCH FROM (race_start - previous_race_start)) / 86400)::NUMERIC,
        2
    ) AS days_since_previous_race
FROM race_calendar
ORDER BY year, race_start;


-- Q08: Grand Prix Winners
SELECT
    meeting_key,
    year,
    meeting_name,
    driver_number,
    driver_name,
    team_name,
    points
FROM v_race_results_analytics
WHERE position = 1
ORDER BY year, race_start;


-- Q09: Total Race Wins Per Driver
SELECT
    driver_number,
    driver_name,
    COUNT(*) AS race_wins
FROM v_race_results_analytics
WHERE position = 1
GROUP BY driver_number, driver_name
ORDER BY race_wins DESC, driver_name;


-- Q10: Podium Finishes Per Team
SELECT
    team_id,
    team_name,
    COUNT(*) AS podium_finishes
FROM v_race_results_analytics
WHERE position BETWEEN 1 AND 3
GROUP BY team_id, team_name
ORDER BY podium_finishes DESC, team_name;


-- Q11: Drivers with DNF, DNS or DSQ
SELECT
    driver_number,
    driver_name,
    team_name,
    meeting_name,
    year,
    dnf,
    dns,
    dsq
FROM v_race_results_analytics
WHERE dnf OR dns OR dsq
ORDER BY year, meeting_name, driver_name;


-- Q12: DNF, DNS and DSQ Summary
SELECT
    COUNT(*) FILTER (WHERE dnf) AS dnf_count,
    COUNT(*) FILTER (WHERE dns) AS dns_count,
    COUNT(*) FILTER (WHERE dsq) AS dsq_count
FROM v_race_results_analytics;


-- Q13: Drivers Representing Multiple Teams
SELECT
    driver_number,
    driver_name,
    COUNT(DISTINCT team_id) AS team_count,
    STRING_AGG(DISTINCT team_name, ', ' ORDER BY team_name) AS teams
FROM v_race_results_analytics
GROUP BY driver_number, driver_name
HAVING COUNT(DISTINCT team_id) > 1
ORDER BY team_count DESC, driver_name;


-- Q14: Average Classified Finishing Position
SELECT
    driver_number,
    driver_name,
    ROUND(AVG(position)::NUMERIC, 2) AS average_finish_position,
    COUNT(*) AS classified_races
FROM v_race_results_analytics
WHERE
    position IS NOT NULL
    AND NOT dnf
    AND NOT dns
    AND NOT dsq
GROUP BY driver_number, driver_name
ORDER BY average_finish_position, driver_name;


-- Q15: Team Top-10 Finishes
SELECT
    team_id,
    team_name,
    COUNT(*) AS top_10_finishes
FROM v_race_results_analytics
WHERE position BETWEEN 1 AND 10
GROUP BY team_id, team_name
ORDER BY top_10_finishes DESC, team_name;


-- Q16: Fastest Stationary Pit Stops
SELECT
    meeting_name,
    driver_name,
    team_name,
    lap_number,
    stop_duration_seconds
FROM v_pit_stops_analytics
WHERE stop_duration_seconds IS NOT NULL
ORDER BY stop_duration_seconds ASC
LIMIT 10;


-- Q17: Average Pit Stop Duration by Team
SELECT
    team_id,
    team_name,
    ROUND(AVG(stop_duration_seconds), 3) AS avg_stop_duration_seconds,
    COUNT(stop_duration_seconds) AS measured_stops
FROM v_pit_stops_analytics
WHERE stop_duration_seconds IS NOT NULL
GROUP BY team_id, team_name
ORDER BY avg_stop_duration_seconds ASC;


-- Q18: Pit Stops Per Grand Prix
SELECT
    meeting_key,
    year,
    meeting_name,
    COUNT(*) AS total_pit_stops,
    COUNT(stop_duration_seconds) AS measured_stationary_stops
FROM v_pit_stops_analytics
GROUP BY meeting_key, year, meeting_name
ORDER BY year, meeting_name;


-- Q19: Tyre Compounds and Valid Stint Laps
SELECT
    compound,
    COUNT(*) AS valid_stints,
    SUM(stint_laps) AS total_stint_laps,
    ROUND(AVG(stint_laps)::NUMERIC, 2) AS average_stint_laps
FROM v_tyre_stints_analytics
WHERE
    is_valid_lap_range = TRUE
    AND stint_laps IS NOT NULL
    AND compound IS NOT NULL
GROUP BY compound
ORDER BY total_stint_laps DESC;


-- Q20: Longest Valid Tyre Stints
SELECT
    meeting_name,
    driver_name,
    team_name,
    compound,
    lap_start,
    lap_end,
    stint_laps
FROM v_tyre_stints_analytics
WHERE
    is_valid_lap_range = TRUE
    AND stint_laps IS NOT NULL
ORDER BY stint_laps DESC
LIMIT 10;


-- Q21: Observational Tyre Strategy Comparison
SELECT
    compound,
    COUNT(*) AS stint_sample_size,
    COUNT(DISTINCT session_key) AS race_sample_size,
    ROUND(AVG(stint_laps)::NUMERIC, 2) AS average_stint_laps,
    ROUND(AVG(tyre_age_at_start)::NUMERIC, 2) AS average_tyre_age_at_start
FROM v_tyre_stints_analytics
WHERE
    is_valid_lap_range = TRUE
    AND stint_laps IS NOT NULL
    AND compound IS NOT NULL
GROUP BY compound
ORDER BY average_stint_laps DESC;


-- Q22: Winner's Opening Tyre Compound
WITH race_winners AS (
    SELECT
        session_key,
        driver_number,
        driver_name,
        meeting_name,
        year
    FROM v_race_results_analytics
    WHERE position = 1
),
opening_stints AS (
    SELECT
        session_key,
        driver_number,
        compound,
        stint_number,
        ROW_NUMBER() OVER (
            PARTITION BY session_key, driver_number
            ORDER BY lap_start, stint_number
        ) AS stint_order
    FROM v_tyre_stints_analytics
    WHERE
        is_valid_lap_range = TRUE
        AND lap_start IS NOT NULL
)
SELECT
    w.year,
    w.meeting_name,
    w.driver_name,
    o.compound AS opening_tyre_compound
FROM race_winners AS w
INNER JOIN opening_stints AS o
    ON o.session_key = w.session_key
    AND o.driver_number = w.driver_number
    AND o.stint_order = 1
ORDER BY w.year, w.meeting_name;


-- Q23: Hottest Grand Prix Races
SELECT
    meeting_name,
    year,
    country_name,
    ROUND(MAX(max_track_temp)::NUMERIC, 2) AS highest_track_temperature
FROM v_race_weather_analytics
WHERE max_track_temp IS NOT NULL
GROUP BY meeting_key, meeting_name, year, country_name
ORDER BY highest_track_temperature DESC
LIMIT 10;


-- Q24: Wet Races and Pit Stop Counts
SELECT
    w.meeting_name,
    w.year,
    w.had_rain,
    COUNT(p.session_key) AS total_pit_stops
FROM v_race_weather_analytics AS w
LEFT JOIN v_pit_stops_analytics AS p
    ON p.session_key = w.session_key
GROUP BY w.session_key, w.meeting_key, w.meeting_name, w.year, w.had_rain
ORDER BY w.year, w.meeting_name;


-- Q25: Wet vs Dry Race Pit Stop Comparison
SELECT
    CASE
        WHEN w.had_rain = TRUE THEN 'Wet'
        WHEN w.had_rain = FALSE THEN 'Dry'
        ELSE 'Unknown'
    END AS race_condition,
    COUNT(DISTINCT w.session_key) AS race_sample_size,
    COUNT(p.session_key) AS total_pit_stops,
    ROUND(
        COUNT(p.session_key)::NUMERIC
        / NULLIF(COUNT(DISTINCT w.session_key), 0),
        2
    ) AS average_pit_stops_per_race
FROM v_race_weather_analytics AS w
LEFT JOIN v_pit_stops_analytics AS p
    ON p.session_key = w.session_key
GROUP BY
    CASE
        WHEN w.had_rain = TRUE THEN 'Wet'
        WHEN w.had_rain = FALSE THEN 'Dry'
        ELSE 'Unknown'
    END
ORDER BY race_condition;


-- Q26: Races by Track Temperature Band
SELECT
    track_temperature_band,
    COUNT(DISTINCT meeting_key) AS grand_prix_count,
    ROUND(AVG(avg_track_temp)::NUMERIC, 2) AS average_track_temperature,
    ROUND(MAX(max_track_temp)::NUMERIC, 2) AS highest_track_temperature
FROM v_race_weather_analytics
WHERE track_temperature_band IS NOT NULL
GROUP BY track_temperature_band
ORDER BY
    CASE track_temperature_band
        WHEN 'Below 30' THEN 1
        WHEN '30 to 40' THEN 2
        WHEN 'Above 40' THEN 3
        ELSE 4
    END;







