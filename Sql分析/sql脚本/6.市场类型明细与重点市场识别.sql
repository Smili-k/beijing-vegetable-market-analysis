USE beijing_agri_analysis;


-- 市场类型明细与重点市场识别


with market_zhibiao1 as(
select
market_id,
sum(volume_kg)as total_volume,
count(distinct product_name)as record,
count(distinct trade_date)as day
from vegetable_market_price
group by market_id,trade_date
),
-- 日均指标
market_zhibiao2 as(
select
market_id,
avg(total_volume)as total_volume,
avg(record)as record,
count(day)as day
from market_zhibiao1
group by market_id
),
-- 平均指标
market_zhibiao3 as(
select *,
avg(total_volume)over()as avgvolume,
avg(record)over()as avgrecord
from market_zhibiao2
),

-- 四象限
market_zhibiao4 as(
select *,
case
	when total_volume>=avgvolume and record>=avgrecord then'第一象限：高供应量高丰富度'
	when total_volume<avgvolume and record>=avgrecord then'第二象限：低供应量高丰富度'
	when total_volume>=avgvolume and record<avgrecord then'第三象限：高供应量低丰富度'
	else '第四象限：低供应量低丰富度'
end as market_type
from market_zhibiao3
),
market_rank AS (

    SELECT
        *,

        ROW_NUMBER() OVER(

            PARTITION BY market_type

            ORDER BY

                -- 第一象限：供应量优先
                CASE
                    WHEN market_type LIKE '第一象限%'
                    THEN total_volume
                END DESC,

                CASE
                    WHEN market_type LIKE '第一象限%'
                    THEN record
                END DESC,

                -- 第二象限：品种丰富度优先
                CASE
                    WHEN market_type LIKE '第二象限%'
                    THEN record
                END DESC,

                CASE
                    WHEN market_type LIKE '第二象限%'
                    THEN total_volume
                END DESC,

                -- 第三象限：供应量优先
                CASE
                    WHEN market_type LIKE '第三象限%'
                    THEN total_volume
                END DESC,

                CASE
                    WHEN market_type LIKE '第三象限%'
                    THEN record
                END ASC,

                -- 第四象限：优先识别较弱市场
                CASE
                    WHEN market_type LIKE '第四象限%'
                    THEN total_volume
                END ASC,

                CASE
                    WHEN market_type LIKE '第四象限%'
                    THEN record
                END ASC,

                market_id

        ) AS type_rank

    FROM market_zhibiao4

)

-- 输出
SELECT

    market_id,

    day,

    ROUND(total_volume, 2)
        AS avg_daily_volume,

    ROUND(record, 2)
        AS avg_daily_product_count,

    market_type,

    type_rank

FROM market_rank

WHERE type_rank <= 3

ORDER BY

    CASE
        WHEN market_type LIKE '第一象限%' THEN 1
        WHEN market_type LIKE '第二象限%' THEN 2
        WHEN market_type LIKE '第三象限%' THEN 3
        ELSE 4
    END,

    type_rank;
