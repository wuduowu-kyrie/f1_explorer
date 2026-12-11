USE f1_project;

-- 新窗口里重新设置查询参数
SET @q6_selected_season = 2021;
SET @q6_selected_round = 1;
SET @q6_driver_ref = 'hamilton';
SET @q6_start_lap = 1;
SET @q6_end_lap = 10;

-- 实际执行查询，显示执行计划和各步骤的耗时
-- 这是原始索引方案，不创建或删除任何索引
EXPLAIN ANALYZE
SELECT
    r.season,
    r.round_number,
    r.race_name,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,

    -- 圈号、位置和原始圈速（毫秒）
    lt.lap_number,
    lt.position,
    lt.lap_time_ms,

    -- 转换成“分钟:秒.毫秒”
    CONCAT(
        FLOOR(lt.lap_time_ms / 60000),
        ':',
        LPAD(FLOOR(MOD(lt.lap_time_ms, 60000) / 1000), 2, '0'),
        '.',
        LPAD(MOD(lt.lap_time_ms, 1000), 3, '0')
    ) AS formatted_lap_time,

    -- 保留数据质量标记，与原Q6查询一致
    lt.beyond_official_lap_count,
    lt.race_time_outlier

FROM LapTimes AS lt
JOIN Races AS r
    ON lt.race_id = r.race_id
JOIN Drivers AS d
    ON lt.driver_id = d.driver_id

-- 固定比赛、车手和圈数，方便公平比较
WHERE r.season = @q6_selected_season
  AND r.round_number = @q6_selected_round
  AND d.driver_ref = @q6_driver_ref
  AND lt.lap_number BETWEEN @q6_start_lap AND @q6_end_lap

ORDER BY lt.lap_number;