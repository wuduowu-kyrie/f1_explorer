USE f1_project;

-- 设置查询条件
SET @q6_selected_season = 2021;
SET @q6_selected_round = 1;       -- 2021年第1站是巴林站
SET @q6_driver_ref = 'hamilton';
SET @q6_start_lap = 1;
SET @q6_end_lap = 10;

SELECT
    -- 比赛信息和车手姓名
    r.season,
    r.round_number,
    r.race_name,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,

    -- 圈号和这一圈记录的位置
    lt.lap_number,
    lt.position,

    -- 原始圈速，单位：毫秒
    lt.lap_time_ms,

    -- 把毫秒转换成“分钟:秒.毫秒”，方便阅读
    CONCAT(
        -- 60000毫秒等于1分钟，FLOOR向下取整
        FLOOR(lt.lap_time_ms / 60000),
        ':',

        -- MOD取余数，去掉完整分钟后再计算秒数
        -- LPAD把不足两位的秒数补零，例如9变成09
        LPAD(
            FLOOR(MOD(lt.lap_time_ms, 60000) / 1000),
            2,
            '0'
        ),
        '.',

        -- 剩余毫秒补足三位，例如8变成008
        LPAD(MOD(lt.lap_time_ms, 1000), 3, '0')
    ) AS formatted_lap_time,

    -- 质量标记：1表示该圈号超出源成绩记录的完成圈数
    lt.beyond_official_lap_count,

    -- 质量标记：1表示圈速被统计规则标为异常值
    -- 被标记不代表数据错误，本查询仍保留这些圈
    lt.race_time_outlier

-- 从圈速表出发
FROM LapTimes AS lt

-- 通过比赛编号，连接比赛信息
JOIN Races AS r
    ON lt.race_id = r.race_id

-- 通过车手编号，连接车手信息
JOIN Drivers AS d
    ON lt.driver_id = d.driver_id

-- 筛选年份、分站和车手
WHERE r.season = @q6_selected_season
  AND r.round_number = @q6_selected_round
  AND d.driver_ref = @q6_driver_ref

-- BETWEEN包含两端，这里包括第1圈和第10圈
  AND lt.lap_number BETWEEN @q6_start_lap AND @q6_end_lap

-- 按圈号先后排列，不是按圈速快慢排列
ORDER BY lt.lap_number;