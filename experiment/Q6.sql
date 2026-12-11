USE f1_project;

SET @q6_selected_season = 2021;
SET @q6_selected_round = 1;       -- First race in 2021 is Bahrain Grand Prix
SET @q6_driver_ref = 'hamilton';
SET @q6_start_lap = 1;
SET @q6_end_lap = 10;

SELECT
    -- Race info and Driver name
    r.season,
    r.round_number,
    r.race_name,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,

    -- Lap number and position of the lap
    lt.lap_number,
    lt.position,

    -- Original laptime in Milliseconds
    lt.lap_time_ms,

    -- Converted laptime in Minute:Second.Millisecond
    CONCAT(
        FLOOR(lt.lap_time_ms / 60000),
        ':',

        LPAD(
            FLOOR(MOD(lt.lap_time_ms, 60000) / 1000),
            2,
            '0'
        ),
        '.',

        LPAD(MOD(lt.lap_time_ms, 1000), 3, '0')
    ) AS formatted_lap_time,

    -- Quality Mark: 1 means the lap is out of range beyond official lap count
    lt.beyond_official_lap_count,

    -- Quality Mark: 1 means the laptime is an outlier
    -- Marked does not mean error in data, the query keeps these records
    lt.race_time_outlier

FROM LapTimes AS lt

JOIN Races AS r
    ON lt.race_id = r.race_id

JOIN Drivers AS d
    ON lt.driver_id = d.driver_id

WHERE r.season = @q6_selected_season
  AND r.round_number = @q6_selected_round
  AND d.driver_ref = @q6_driver_ref

  AND lt.lap_number BETWEEN @q6_start_lap AND @q6_end_lap

ORDER BY lt.lap_number;