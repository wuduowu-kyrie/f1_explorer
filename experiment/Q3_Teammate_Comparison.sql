-- Select project database
USE f1_project;

-- Set search conditions: Season 2024, Constructor McLaren
SET @q3_selected_season = 2024;
SET @q3_constructor_ref = 'mclaren';

SELECT
    -- Basic information of race
    r.season,
    r.round_number,
    r.race_name,
    c.name AS constructor,

    -- First Driver
    -- Name, Grid Position, Result, Points, Status
    CONCAT(d1.given_name, ' ', d1.family_name) AS driver_1,
    res1.grid_position AS driver_1_grid,
    res1.result_order AS driver_1_result,
    res1.points AS driver_1_points,
    res1.status_text AS driver_1_status,

    -- Second Driver
    CONCAT(d2.given_name, ' ', d2.family_name) AS driver_2,
    res2.grid_position AS driver_2_grid,
    res2.result_order AS driver_2_result,
    res2.points AS driver_2_points,
    res2.status_text AS driver_2_status,

    -- The less number of result order, the better finishing position
    -- Keep the original search column higher_finisher
    -- Only compares the result order, one might not finish the race
    CASE
        WHEN res1.result_order < res2.result_order
            THEN CONCAT(d1.given_name, ' ', d1.family_name)
        ELSE CONCAT(d2.given_name, ' ', d2.family_name)
    END AS higher_finisher,

    ABS(res1.result_order - res2.result_order) AS result_position_gap

FROM Results AS res1
JOIN Results AS res2

    -- Condition 1: Must be in the same race
    ON res1.race_id = res2.race_id

    -- Condition 2: Must be in the same team
   AND res1.constructor_id = res2.constructor_id

    -- Condition 3: Avoid comparing with oneself
   AND res1.driver_id < res2.driver_id

JOIN Races AS r
    ON res1.race_id = r.race_id

JOIN Constructors AS c
    ON res1.constructor_id = c.constructor_id

JOIN Drivers AS d1
    ON res1.driver_id = d1.driver_id
JOIN Drivers AS d2
    ON res2.driver_id = d2.driver_id

WHERE r.season = @q3_selected_season
  AND c.constructor_ref = @q3_constructor_ref

ORDER BY r.round_number;