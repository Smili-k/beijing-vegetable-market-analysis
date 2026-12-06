-- ==========================================
-- 项目名称：北京农产品批发市场数据分析
-- 数据库：beijing_agri_analysis
-- 数据表：vegetable_market_price
-- 脚本名称：数据质量审查
-- 分析目的：检查清洗后数据完整性和准确性
-- ==========================================

USE beijing_agri_analysis;


-- 1. 数据基本情况统计

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT market_id) AS market_count,
    COUNT(DISTINCT product_name) AS product_count,
    MIN(trade_date) AS start_date,
    MAX(trade_date) AS end_date
FROM vegetable_market_price;


-- 2. 检查字段缺失情况

SELECT
    SUM(market_id IS NULL) AS market_null,
    SUM(trade_date IS NULL) AS date_null,
    SUM(product_name IS NULL) AS product_null,
    SUM(mid_price IS NULL) AS price_null,
    SUM(volume_kg IS NULL) AS volume_null
FROM vegetable_market_price;


-- 3. 检查价格异常情况

SELECT
    price_check,
    COUNT(*) AS record_count
FROM vegetable_market_price
GROUP BY price_check;


-- 4. 检查重复值情况
SELECT
    market_id,
    trade_date,
    product_name,
    COUNT(*) AS record_count
FROM vegetable_market_price
GROUP BY
    market_id,
    trade_date,
    product_name
HAVING COUNT(*) > 1
ORDER BY record_count desc;
