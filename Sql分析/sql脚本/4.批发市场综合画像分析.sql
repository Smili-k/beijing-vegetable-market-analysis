use beijing_agri_analysis;

-- 批发市场综合画像分析


-- 市场供应量
with market_supply as(select
market_id,
sum(volume_kg)as total_volume
from vegetable_market_price
group by market_id
),
-- 市场蔬菜品种丰富度
market_pinzhong as(select
market_id,
count(distinct product_name)as record_pinzhong
from vegetable_market_price
group by market_id
),
-- 市场蔬菜价格
market_price as(select
market_id,
avg(mid_price)as avg_price,
sum((mid_price*volume_kg))/nullif(sum(volume_kg),0)as jiaquan_price
from vegetable_market_price
where price_check="正常"
group by market_id
),
-- 维度整合
market as (
select
a.market_id,
a.total_volume,
b.record_pinzhong,
c.avg_price,
c.jiaquan_price
from market_supply a
left join market_pinzhong b
on a.market_id=b.market_id
left join market_price c
on a.market_id=c.market_id
)
-- 结果输出
select
market_id,
total_volume,
rank() over(
order by total_volume desc
)as supply_rank,
record_pinzhong,
rank() over(
order by record_pinzhong desc
)as pinzhog_rank,
avg_price,
rank() over(
order by avg_price
)as avg_price_rank,
jiaquan_price
from market
order by supply_rank,market_id;




-- 批发市场综合评分与排名
-- 综合得分=供应*50%+品种丰富度*50%



-- 供应方面
with market_gongying as(
select
market_id,
sum(volume_kg)as total_volume,
max(sum(volume_kg))over()as max_volume,
min(sum(volume_kg))over()as min_volume
from vegetable_market_price
group by market_id
),
-- 品种方面
market_pinzhong as(
select
market_id,
count(distinct product_name)as total_pinzhong,
max(count(distinct product_name))over()as max_pinzhong,
min(count(distinct product_name))over()as min_pinzhong
from vegetable_market_price
group by market_id
),
-- 聚合
market as (
select
a.market_id,
a.total_volume,
(a.total_volume-a.min_volume)/(a.max_volume-a.min_volume)*100 as fen1,
b.total_pinzhong,
(b.total_pinzhong-b.min_pinzhong)/(b.max_pinzhong-b.min_pinzhong)*100 as fen2
from market_gongying a
left join market_pinzhong b
on a.market_id=b.market_id
)
-- 最终得分与排名
select
market_id,
fen1 as gongyingfen,
fen2 as pinzhongfen,
(fen1*0.5+fen2*0.5)as zongfen,
rank()over(
order by (fen1*0.5+fen2*0.5) desc
)as paiming
from market;
