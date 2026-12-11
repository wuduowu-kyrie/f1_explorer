USE f1_project;

-- 设置查询的年份范围 统计每个赛季各车队的完赛情况、退赛情况和正赛积分。
SET @q5_start_year = 2021;
SET @q5_end_year = 2025;

SELECT
    -- 年份、车队标识和车队名称
    r.season,
    c.constructor_ref,
    c.name AS constructor,

    -- 统计车手参赛成绩记录数，不是比赛场数
    -- 例如：一场比赛有两位车手，就通常贡献2条记录
    COUNT(*) AS race_entries,

    -- 获得分类名次的记录数
    -- 获得分类名次不一定意味着完赛
    SUM(res.is_classified) AS classified_entries,

    -- 完赛记录数：is_finisher为1表示完赛，0表示未完赛
    -- 包括被套圈后完赛的车手
    SUM(res.is_finisher) AS finisher_entries,

    -- 完赛率 = 完赛记录数 / 全部成绩记录数 × 100
    -- 分母也包含未发车等成绩记录
    ROUND(
        100.0 * SUM(res.is_finisher) / COUNT(*),
        1
    ) AS finisher_percentage,

    -- 条件计数：符合这一种状态记1，否则记0，然后求和

    -- 完赛，且没有落后冠军整圈
    SUM(
        CASE WHEN res.status_category = 'finished'
             THEN 1 ELSE 0 END
    ) AS finished_on_lead_lap,

    -- 完赛，但落后冠军一圈或更多
    SUM(
        CASE WHEN res.status_category = 'finished_lapped'
             THEN 1 ELSE 0 END
    ) AS finished_lapped,

    -- 因事故退赛
    SUM(
        CASE WHEN res.status_category = 'accident_retirement'
             THEN 1 ELSE 0 END
    ) AS accident_retirements,

    -- 其他原因退赛
    SUM(
        CASE WHEN res.status_category = 'other_retirement'
             THEN 1 ELSE 0 END
    ) AS other_retirements,

    -- 被取消资格
    SUM(
        CASE WHEN res.status_category = 'disqualified'
             THEN 1 ELSE 0 END
    ) AS disqualifications,

    -- 撤回或未发车，按我们清洗后的状态分类统计
    SUM(
        CASE WHEN res.status_category = 'did_not_start'
             THEN 1 ELSE 0 END
    ) AS did_not_start,

    -- 正赛积分总和，保留原数据中的小数积分
    -- 不含冲刺赛积分，所以不是完整的年度车队积分榜
    SUM(res.points) AS race_points

FROM Results AS res

-- 连接比赛表，得到赛季
JOIN Races AS r
    ON res.race_id = r.race_id

-- 连接车队表，得到车队信息
JOIN Constructors AS c
    ON res.constructor_id = c.constructor_id

-- 只统计指定年份范围
WHERE r.season BETWEEN @q5_start_year AND @q5_end_year

-- 按“赛季＋车队”分组
-- 同一车队在不同赛季会分成不同的行
GROUP BY
    r.season,
    c.constructor_id,
    c.constructor_ref,
    c.name

-- 年份从早到晚排列
-- 同一个年份内，按正赛积分从高到低排列
ORDER BY
    r.season,
    race_points DESC;