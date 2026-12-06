use beijing_agri_analysis;


-- 批发市场上市量排名
select
market_id,
count(distinct trade_date)as total_days,
round(sum(volume_kg),2)as total_volume
from vegetable_market_price
group by market_id
order by total_volume desc;

-- 批发市场供应量占比分析
with zongliang as(
select
market_id,
round(sum(volume_kg),2)as zongliang
from vegetable_market_price
group by market_id
)
select
market_id,
zongliang,
round(zongliang/nullif(round(sum(zongliang) over (),2),0)*100,2)as supply_share
from zongliang
group by market_id
order by supply_share desc;


-- 蔬菜品种上市量排名
select
product_name,
round(sum(volume_kg),2)as total_volume,
round(sum(volume_kg),2)/nullif(round(sum(round(sum(volume_kg),2)) over(),2),0)*100 as zhanbi
from vegetable_market_price
group by product_name
order by total_volume desc;


-- 市场月度供应量环比

with yuedugongying as
(
select
date_format(trade_date,"%y-%m")as start_month,
market_id,
sum(volume_kg)as volume_month
from vegetable_market_price
group by start_month,market_id
),
lastgongying as(
select
start_month,
market_id,
volume_month,
lag(volume_month)over( PARTITION BY market_id order by start_month)as volume_lastmonth
from yuedugongying
)
select
start_month,
market_id,
volume_month,
volume_lastmonth,
round((volume_month-volume_lastmonth)/nullif(volume_lastmonth,0)*100,2)as huanbi
from lastgongying
order by market_id,start_month;

-- 整体月度环比
with yuedugongying as
(
select
date_format(trade_date,"%y-%m")as start_month,
sum(volume_kg)as volume_month
from vegetable_market_price
group by start_month
),
lastgongying as(
select
start_month,
volume_month,
lag(volume_month)over(order by start_month)as volume_lastmonth
from yuedugongying
)
select
start_month,
volume_month,
volume_lastmonth,
round((volume_month-volume_lastmonth)/nullif(volume_lastmonth,0)*100,2)as huanbi
from lastgongying
group by start_month;


-- 不同市场品种丰富度分析
select
market_id,
count(distinct trade_date)as record_day,
count(distinct product_name)as record_pinzhong,
round(sum(volume_kg),2)as total_volume
from vegetable_market_price
group by market_id
order by total_volume desc;
