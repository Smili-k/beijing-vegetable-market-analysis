use beijing_agri_analysis;
-- 统计平均价格最高的十种蔬菜

select
product_name,
round(avg(mid_price),2)as avg_price,
count(*)as record
from vegetable_market_price
where price_check="正常"
group by product_name
order by avg_price desc
limit 10 ;

-- 统计平均价格最低的十种蔬菜

select
product_name,
round(avg(mid_price),2)as avg_price,
count(*)as record
from vegetable_market_price
where price_check="正常"
group by product_name
order by avg_price
limit 10 ;

-- 蔬菜平均价格区间分析

WITH product_avg AS (
    SELECT
        product_name,
        AVG(mid_price) AS avg_price
    FROM vegetable_market_price
    WHERE price_check = '正常'
      AND mid_price IS NOT NULL
    GROUP BY product_name
),

price_class AS (
    SELECT
        product_name,
        avg_price,

        CASE
            WHEN avg_price < 5 THEN '低价蔬菜'
            WHEN avg_price < 10 THEN '中价蔬菜'
            WHEN avg_price < 20 THEN '较高价蔬菜'
            ELSE '高价蔬菜'
        END AS price_level,

        CASE
            WHEN avg_price < 5 THEN 1
            WHEN avg_price < 10 THEN 2
            WHEN avg_price < 20 THEN 3
            ELSE 4
        END AS sort_order

    FROM product_avg
)

SELECT
    price_level,
    COUNT(*) AS product_count,
    ROUND(AVG(avg_price), 2) AS avg_price,
    ROUND(MIN(avg_price), 2) AS min_price,
    ROUND(MAX(avg_price), 2) AS max_price

FROM price_class

GROUP BY price_level, sort_order

ORDER BY sort_order;


-- 蔬菜相对价格波动分析
WITH product_stats AS (
    SELECT
        product_name,

        COUNT(*) AS record_count,

        AVG(mid_price) AS avg_price,

        MIN(mid_price) AS min_price,

        MAX(mid_price) AS max_price,

        STDDEV_POP(mid_price) AS price_stddev

    FROM vegetable_market_price

    WHERE price_check = '正常'
      AND mid_price IS NOT NULL

    GROUP BY product_name
)

SELECT
    product_name,

    record_count,

    ROUND(avg_price, 2) AS avg_price,

    ROUND(min_price, 2) AS min_price,

    ROUND(max_price, 2) AS max_price,

    ROUND(price_stddev, 2) AS price_stddev,

    ROUND(
        price_stddev / NULLIF(avg_price, 0) * 100,
        2
    ) AS cv_percent

FROM product_stats

ORDER BY cv_percent DESC

LIMIT 10;

-- 蔬菜价格波动分析

WITH product_stats AS (
    SELECT
        product_name,

        COUNT(*) AS record_count,

        AVG(mid_price) AS avg_price,

        MIN(mid_price) AS min_price,

        MAX(mid_price) AS max_price,

        STDDEV_POP(mid_price) AS price_stddev

    FROM vegetable_market_price

    WHERE price_check = '正常'
      AND mid_price IS NOT NULL

    GROUP BY product_name
)

SELECT
    product_name,

    record_count,

    ROUND(avg_price, 2) AS avg_price,

    ROUND(min_price, 2) AS min_price,

    ROUND(max_price, 2) AS max_price,

    ROUND(price_stddev, 2) AS price_stddev,

    ROUND(
        price_stddev / NULLIF(avg_price, 0) * 100,
        2
    ) AS cv_percent

FROM product_stats

ORDER BY price_stddev DESC

LIMIT 10;



-- 不同市场蔬菜对比

WITH daily_price AS (
    SELECT
        market_id,
        trade_date,
        product_name,
        AVG(mid_price) AS avg_price
    FROM vegetable_market_price
    WHERE price_check = '正常'
      AND mid_price IS NOT NULL
    GROUP BY
        market_id,
        trade_date,
        product_name
),

market_compare AS (
    SELECT
        a.product_name,
        a.market_id AS market_a,
        b.market_id AS market_b,

        a.avg_price AS price_a,
        b.avg_price AS price_b,

        a.avg_price - b.avg_price AS price_diff,
        ABS(a.avg_price - b.avg_price) AS abs_price_diff

    FROM daily_price a

    INNER JOIN daily_price b

    ON a.trade_date = b.trade_date
    AND a.product_name = b.product_name
    AND a.market_id < b.market_id
)

SELECT
    product_name,
    market_a,
    market_b,

    COUNT(*) AS comparison_days,

    ROUND(AVG(price_a), 2) AS avg_price_a,
    ROUND(AVG(price_b), 2) AS avg_price_b,

    ROUND(AVG(price_diff), 2) AS avg_price_diff,

    ROUND(AVG(abs_price_diff), 2) AS avg_abs_price_diff

FROM market_compare

GROUP BY
    product_name,
    market_a,
    market_b

ORDER BY avg_abs_price_diff DESC

LIMIT 20;
