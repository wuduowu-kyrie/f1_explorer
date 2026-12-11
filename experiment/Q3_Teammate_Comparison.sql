-- 选择项目数据库
USE f1_project;

-- 设置查询条件：2024赛季、McLaren车队
SET @q3_selected_season = 2024;
SET @q3_constructor_ref = 'mclaren';

SELECT
    -- 比赛基本信息
    r.season,
    r.round_number,
    r.race_name,
    c.name AS constructor,

    -- 第一位车手：姓名、发车位置、结果排名、积分、比赛状态
    CONCAT(d1.given_name, ' ', d1.family_name) AS driver_1,
    res1.grid_position AS driver_1_grid,
    res1.result_order AS driver_1_result,
    res1.points AS driver_1_points,
    res1.status_text AS driver_1_status,

    -- 第二位车手：同样的信息
    CONCAT(d2.given_name, ' ', d2.family_name) AS driver_2,
    res2.grid_position AS driver_2_grid,
    res2.result_order AS driver_2_result,
    res2.points AS driver_2_points,
    res2.status_text AS driver_2_status,

    -- 排名数字越小，名次越靠前
    -- 保留原查询的列名 higher_finisher
    -- 但这里只比较结果排名，没有要求两位车手都完赛
    CASE
        WHEN res1.result_order < res2.result_order
            THEN CONCAT(d1.given_name, ' ', d1.family_name)
        ELSE CONCAT(d2.given_name, ' ', d2.family_name)
    END AS higher_finisher,

    -- ABS取绝对值：例如第2名和第8名，相差6位
    ABS(res1.result_order - res2.result_order) AS result_position_gap

-- 同一张成绩表使用两次，这叫“自连接”
-- res1表示第一位车手的成绩，res2表示第二位车手的成绩
FROM Results AS res1
JOIN Results AS res2

    -- 条件1：必须参加同一场比赛
    ON res1.race_id = res2.race_id

    -- 条件2：必须属于同一车队
   AND res1.constructor_id = res2.constructor_id

    -- 条件3：避免自己和自己比较，也避免A-B、B-A重复出现
    -- 这里只按编号确定左右顺序，不代表谁表现更好
   AND res1.driver_id < res2.driver_id

-- 连接比赛表，获得年份、分站和比赛名称
JOIN Races AS r
    ON res1.race_id = r.race_id

-- 连接车队表，获得车队名称和查询用的车队标识
JOIN Constructors AS c
    ON res1.constructor_id = c.constructor_id

-- 分别查出两位车手的姓名
JOIN Drivers AS d1
    ON res1.driver_id = d1.driver_id
JOIN Drivers AS d2
    ON res2.driver_id = d2.driver_id

-- 只保留指定赛季、指定车队
WHERE r.season = @q3_selected_season
  AND c.constructor_ref = @q3_constructor_ref

-- 按分站顺序展示
ORDER BY r.round_number;