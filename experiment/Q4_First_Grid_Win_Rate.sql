USE f1_project;

-- Searches races from 2015 to 2025.
-- Pole-to-win rate in different circuits.
SET @q4_start_year = 2015;
SET @q4_end_year = 2025;

SET @q4_minimum_races = 3;

WITH pole_results AS (
    SELECT
        r.race_id,
        ci.circuit_id,
        ci.name AS circuit_name,

        -- Pole Driver:
        -- If final position == 1, count as 1 for winning
        -- Otherwise count as 0
        CASE
            WHEN res.result_order = 1 THEN 1
            ELSE 0
        END AS pole_won

    FROM Races AS r

    JOIN Circuits AS ci
        ON r.circuit_id = ci.circuit_id

    JOIN Results AS res
        ON r.race_id = res.race_id

    WHERE r.season BETWEEN @q4_start_year AND @q4_end_year

      AND res.grid_position = 1
)

SELECT
    circuit_id,
    circuit_name,

    COUNT(*) AS races_held,

    -- Since pole-to-win (ptw) only has 0 or 1, the sum is the number of races ptw.
    SUM(pole_won) AS wins_from_first_grid,

    -- Won rate = Number of ptws / races held × 100
    -- ROUND(..., 1)表示保留一位小数
    ROUND(
        100.0 * SUM(pole_won) / COUNT(*),
        1
    ) AS win_percentage

FROM pole_results

GROUP BY circuit_id, circuit_name

HAVING COUNT(*) >= @q4_minimum_races

ORDER BY
    win_percentage DESC,
    races_held DESC;