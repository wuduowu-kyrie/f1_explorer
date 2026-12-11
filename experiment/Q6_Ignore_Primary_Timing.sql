USE f1_project;

-- 保持与原方案完全相同的查询条件
SET @q6_selected_season = 2021;
SET @q6_selected_round = 1;
SET @q6_driver_ref = 'hamilton';
SET @q6_start_lap = 1;
SET @q6_end_lap = 10;

-- 第一步：查看忽略主键后的执行计划
EXPLAIN ANALYZE
SELECT
    r.season,
    r.round_number,
    r.race_name,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,
    lt.lap_number,
    lt.position,
    lt.lap_time_ms,

    -- 将圈速转换成“分钟:秒.毫秒”
    CONCAT(
        FLOOR(lt.lap_time_ms / 60000),
        ':',
        LPAD(FLOOR(MOD(lt.lap_time_ms, 60000) / 1000), 2, '0'),
        '.',
        LPAD(MOD(lt.lap_time_ms, 1000), 3, '0')
    ) AS formatted_lap_time,

    lt.beyond_official_lap_count,
    lt.race_time_outlier

-- 唯一的查询逻辑变化：
-- 本次查询不使用LapTimes的主键索引，不会删除主键
FROM LapTimes AS lt IGNORE INDEX (PRIMARY)

JOIN Races AS r
    ON lt.race_id = r.race_id
JOIN Drivers AS d
    ON lt.driver_id = d.driver_id

WHERE r.season = @q6_selected_season
  AND r.round_number = @q6_selected_round
  AND d.driver_ref = @q6_driver_ref
  AND lt.lap_number BETWEEN @q6_start_lap AND @q6_end_lap

ORDER BY lt.lap_number;