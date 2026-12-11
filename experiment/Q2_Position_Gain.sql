USE f1_project;

SET @q2_start_year = 2015;
SET @q2_end_year = 2025;
SET @q2_min_eligible_races = 20;

SELECT
    d.driver_ref,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,
    COUNT(*) AS eligible_races,
    SUM(
        CASE
            WHEN res.grid_position > res.result_order THEN 1
            ELSE 0
        END
    ) AS races_with_position_gain,
    SUM(res.grid_position - res.result_order) AS total_position_gain,
    ROUND(
        AVG(res.grid_position - res.result_order), 2
    ) AS average_position_gain,
    MAX(res.grid_position - res.result_order) AS best_single_race_gain
FROM Results AS res
JOIN Drivers AS d
    ON res.driver_id = d.driver_id
JOIN Races AS r
    ON res.race_id = r.race_id
WHERE r.season BETWEEN @q2_start_year AND @q2_end_year
  AND res.eligible_position_gain = 1
GROUP BY
    d.driver_id,
    d.driver_ref,
    d.given_name,
    d.family_name
HAVING COUNT(*) >= @q2_min_eligible_races
ORDER BY
    total_position_gain DESC,
    average_position_gain DESC
LIMIT 15;