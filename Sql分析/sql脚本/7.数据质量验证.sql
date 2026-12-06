USE beijing_agri_analysis;

-- 数据质量与指标验证


-- 数据总量检查
WITH market_days AS (

    SELECT
        market_id,

        COUNT(DISTINCT trade_date) AS valid_days,

        MIN(trade_date) AS first_date,

        MAX(trade_date) AS last_date,

        COUNT(*) AS total_records

    FROM vegetable_market_price

    WHERE market_id IS NOT NULL
      AND trade_date IS NOT NULL

    GROUP BY market_id

)


SELECT

    COUNT(*) AS market_count,

    MIN(valid_days) AS min_days,

    MAX(valid_days) AS max_days,

    ROUND(AVG(valid_days), 2) AS avg_days,

    SUM(total_records) AS total_records

FROM market_days;

-- 检查市场数据覆盖情况
SELECT

    market_id,

    COUNT(DISTINCT trade_date) AS valid_days,

    MIN(trade_date) AS first_date,

    MAX(trade_date) AS last_date,

    DATEDIFF(
        MAX(trade_date),
        MIN(trade_date)
    ) + 1 AS calendar_days,

    ROUND(
        COUNT(DISTINCT trade_date) /
        (DATEDIFF(MAX(trade_date), MIN(trade_date)) + 1)
        * 100,
        2
    ) AS coverage_ratio,

    COUNT(*) AS total_records

FROM vegetable_market_price

WHERE market_id IS NOT NULL
  AND trade_date IS NOT NULL

GROUP BY market_id

ORDER BY valid_days ASC;


-- 统一时间范围检查

SELECT

    market_id,

    COUNT(DISTINCT trade_date) AS valid_days,

    ROUND(
        COUNT(DISTINCT trade_date) / 61 * 100,
        2
    ) AS coverage_ratio,

    COUNT(*) AS total_records

FROM vegetable_market_price

WHERE trade_date >= '2025-09-01'
  AND trade_date < '2025-11-01'
  AND market_id IS NOT NULL

GROUP BY market_id

ORDER BY valid_days ASC;



-- 找出市场缺失日期数


WITH RECURSIVE calendar AS (

    SELECT DATE('2025-09-01') AS check_date

    UNION ALL

    SELECT DATE_ADD(check_date, INTERVAL 1 DAY)

    FROM calendar

    WHERE check_date < '2025-10-31'

),

target_markets AS (

    SELECT 10001 AS market_id
    UNION ALL SELECT 90
    UNION ALL SELECT 72

),

actual_dates AS (

    SELECT DISTINCT
        market_id,
        DATE(trade_date) AS trade_date

    FROM vegetable_market_price

    WHERE trade_date >= '2025-09-01'
      AND trade_date < '2025-11-01'
      AND market_id IN (10001, 90, 72)

)



SELECT

    m.market_id,

    COUNT(*) AS missing_days

FROM target_markets m

CROSS JOIN calendar c

LEFT JOIN actual_dates a

    ON m.market_id = a.market_id
    AND c.check_date = a.trade_date

WHERE a.trade_date IS NULL

GROUP BY m.market_id

ORDER BY missing_days DESC;

-- 全部市场缺失日期检查

WITH RECURSIVE calendar AS (

    SELECT DATE('2025-09-01') AS check_date

    UNION ALL

    SELECT DATE_ADD(check_date, INTERVAL 1 DAY)

    FROM calendar

    WHERE check_date < '2025-10-31'

),

market_list AS (

    SELECT DISTINCT
        market_id

    FROM vegetable_market_price

    WHERE market_id IS NOT NULL

),

actual_dates AS (

    SELECT DISTINCT
        market_id,
        DATE(trade_date) AS trade_date

    FROM vegetable_market_price

    WHERE trade_date >= '2025-09-01'
      AND trade_date < '2025-11-01'

)

SELECT

    m.market_id,

    c.check_date AS missing_date

FROM market_list m

CROSS JOIN calendar c

LEFT JOIN actual_dates a

    ON m.market_id = a.market_id
    AND c.check_date = a.trade_date

WHERE a.market_id IS NULL

ORDER BY
    m.market_id,
    c.check_date;
