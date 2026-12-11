USE f1_project;

-- Set range for drivers and years
SET @q1_driver_ref = 'hamilton';
SET @q1_start_year = 2021;
SET @q1_end_year = 2025;

SELECT
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,
    r.season,
    r.round_number,
    r.race_name,
    r.race_date,
    ci.name AS circuit_name,
    c.name AS constructor,
    res.grid_position,
    res.result_order,
    res.points,
    res.status_text,
    CASE
        WHEN res.eligible_position_gain = 1
        THEN res.grid_position - res.result_order
        ELSE NULL
    END AS position_gain
FROM Results AS res
JOIN Drivers AS d
    ON res.driver_id = d.driver_id
JOIN Races AS r
    ON res.race_id = r.race_id
JOIN Circuits AS ci
    ON r.circuit_id = ci.circuit_id
JOIN Constructors AS c
    ON res.constructor_id = c.constructor_id
WHERE d.driver_ref = @q1_driver_ref
  AND r.season BETWEEN @q1_start_year AND @q1_end_year
ORDER BY r.season, r.round_number;