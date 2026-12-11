USE f1_project;

-- 查询2015至2025年的比赛 在不同赛道，从第一位发车的车手，有多大比例最终获胜？
SET @q4_start_year = 2015;
SET @q4_end_year = 2025;

-- 至少有3场符合条件的比赛，才纳入赛道统计
SET @q4_minimum_races = 3;

-- WITH定义一个临时查询结果，供后面的SELECT使用
-- 它不会创建永久表，只在这一条SQL中有效
WITH pole_results AS (
    SELECT
        r.race_id,
        ci.circuit_id,
        ci.name AS circuit_name,

        -- 第一位发车的车手：
        -- 如果最终排名为1，记为1，表示获胜
        -- 否则记为0，表示没有获胜
        CASE
            WHEN res.result_order = 1 THEN 1
            ELSE 0
        END AS pole_won

    FROM Races AS r

    -- 找出这场比赛所在的赛道
    JOIN Circuits AS ci
        ON r.circuit_id = ci.circuit_id

    -- 找出这场比赛的车手成绩
    JOIN Results AS res
        ON r.race_id = res.race_id

    WHERE r.season BETWEEN @q4_start_year AND @q4_end_year

        -- 只保留第一位发车的车手
        -- 这里看的是正赛发车位置，不是排位赛成绩
      AND res.grid_position = 1
)

SELECT
    circuit_id,
    circuit_name,

    -- 该赛道有多少场比赛包含符合条件的第一发车位记录
    COUNT(*) AS races_held,

    -- pole_won只有0或1，相加就得到获胜次数
    SUM(pole_won) AS wins_from_first_grid,

    -- 获胜率 = 获胜次数 / 符合条件的比赛数 × 100
    -- ROUND(..., 1)表示保留一位小数
    ROUND(
        100.0 * SUM(pole_won) / COUNT(*),
        1
    ) AS win_percentage

FROM pole_results

-- 把同一个赛道的比赛放在一起统计
GROUP BY circuit_id, circuit_name

-- 分组后，排除比赛样本少于3场的赛道
HAVING COUNT(*) >= @q4_minimum_races

-- 获胜率从高到低排列
-- 获胜率相同时，样本多的排前面
ORDER BY
    win_percentage DESC,
    races_held DESC;