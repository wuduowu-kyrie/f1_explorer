USE f1_project;

-- Searches finishing, retirements, points for each constructor and each season
SET @q5_end_year = 2025;

SELECT
    r.season,
    c.constructor_ref,
    c.name AS constructor,

    -- Count records of race entries.
    -- e.g. Two drivers enters a race, will count as 2 records.
    COUNT(*) AS race_entries,

    SUM(res.is_classified) AS classified_entries,

    SUM(res.is_finisher) AS finisher_entries,

    -- Finishing rate = Finishing races / All records × 100
    -- All records include races that are DNS (did not start)
    ROUND(
        100.0 * SUM(res.is_finisher) / COUNT(*),
        1
    ) AS finisher_percentage,

    -- Finished, and not lapped by winner
    SUM(
        CASE WHEN res.status_category = 'finished'
             THEN 1 ELSE 0 END
    ) AS finished_on_lead_lap,

    -- Finished, but lapped by winner with at least 1 lap
    SUM(
        CASE WHEN res.status_category = 'finished_lapped'
             THEN 1 ELSE 0 END
    ) AS finished_lapped,

    -- Retired due to accident
    SUM(
        CASE WHEN res.status_category = 'accident_retirement'
             THEN 1 ELSE 0 END
    ) AS accident_retirements,

    -- Retired due to other reasons
    SUM(
        CASE WHEN res.status_category = 'other_retirement'
             THEN 1 ELSE 0 END
    ) AS other_retirements,

    -- Disqualified
    SUM(
        CASE WHEN res.status_category = 'disqualified'
             THEN 1 ELSE 0 END
    ) AS disqualifications,

    -- DNS
    SUM(
        CASE WHEN res.status_category = 'did_not_start'
             THEN 1 ELSE 0 END
    ) AS did_not_start,

    -- Sum of points, excluding sprint races
    SUM(res.points) AS race_points

FROM Results AS res

JOIN Races AS r
    ON res.race_id = r.race_id

JOIN Constructors AS c
    ON res.constructor_id = c.constructor_id

WHERE r.season BETWEEN @q5_start_year AND @q5_end_year

GROUP BY
    r.season,
    c.constructor_id,
    c.constructor_ref,
    c.name

ORDER BY
    r.season,
    race_points DESC;