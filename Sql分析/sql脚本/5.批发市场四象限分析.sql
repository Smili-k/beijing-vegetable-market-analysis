USE beijing_agri_analysis;
-- 批发市场4象限分析


-- 每日指标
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
)

-- 输出
select
market_id,
day,
total_volume,
record,
avgvolume,
avgrecord,
market_type
from market_zhibiao4
order by case
	WHEN market_type LIKE '第一象限%' THEN 1
        WHEN market_type LIKE '第二象限%' THEN 2
        WHEN market_type LIKE '第三象限%' THEN 3
        ELSE 4
    end;



-- 批发市场四象限数量及占比

-- 每日指标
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
-- 计算象限数量
market_xiangxianshu as(
select
market_type,
count(distinct market_id)as shuliang
from market_zhibiao4
group by market_type
)


-- 输出
select
market_type,
shuliang,
shuliang/sum(shuliang)over()*100 as zhanbi
from market_xiangxianshu
order by case
	WHEN market_type LIKE '第一象限%' THEN 1
        WHEN market_type LIKE '第二象限%' THEN 2
        WHEN market_type LIKE '第三象限%' THEN 3
        ELSE 4
    end;
