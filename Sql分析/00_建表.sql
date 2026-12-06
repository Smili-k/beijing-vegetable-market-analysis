CREATE DATABASE IF NOT EXISTS beijing_agri_analysis CHARACTER SET utf8mb4;
USE beijing_agri_analysis;

-- 首次导入使用空表。按输入 CSV 的列顺序映射，日期格式为 yyyy/M/d。
CREATE TABLE IF NOT EXISTS vegetable_market_price (
    market_id INT NOT NULL,
    trade_date DATE NOT NULL,
    product_name VARCHAR(100) NOT NULL,
    high_price DECIMAL(12, 2),
    low_price DECIMAL(12, 2),
    mid_price DECIMAL(12, 2),
    volume_kg BIGINT,
    parent_category VARCHAR(100),
    price_check VARCHAR(20),
    PRIMARY KEY (market_id, trade_date, product_name)
);
