-- 02 数据清洗 (MySQL 8.0+ 语法)
-- 目标: 去重、剔除缺失/异常记录, 生成可直接分析的表 retail_orders_clean

-- 2.1 数据质量核查: 重复订单明细
-- OUTPUT: quality_duplicates.csv
SELECT order_id, product_name, order_date, unit_price, quantity, COUNT(*) AS dup_count
FROM retail_orders_raw
GROUP BY order_id, product_name, order_date, unit_price, quantity
HAVING COUNT(*) > 1
ORDER BY dup_count DESC;

-- 2.2 去重: 按业务主键(订单号+商品+日期+单价+数量)保留 1 条
-- 使用窗口函数 ROW_NUMBER(), MySQL 8.0+ 支持
DROP TABLE IF EXISTS retail_orders_dedup;

CREATE TABLE retail_orders_dedup AS
SELECT order_id, order_date, ship_date, region, city, store, channel,
       category, sub_category, product_name, quantity, unit_price,
       discount, sales, profit, return_flag, customer_level
FROM (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY order_id, product_name, order_date, unit_price, quantity
               ORDER BY order_id
           ) AS rn
    FROM retail_orders_raw
) t
WHERE rn = 1;

-- 2.3 过滤缺失与异常, 并标准化退货标记(是->1, 否->0)
DROP TABLE IF EXISTS retail_orders_clean;

CREATE TABLE retail_orders_clean AS
SELECT order_id, order_date, ship_date, region, city, store, channel,
       category, sub_category, product_name, quantity, unit_price,
       discount, sales, profit,
       CASE WHEN return_flag = '是' THEN 1 ELSE 0 END AS return_flag,
       customer_level
FROM retail_orders_dedup
WHERE quantity > 0
  AND discount BETWEEN 0 AND 0.6
  AND unit_price IS NOT NULL AND unit_price > 0
  AND sales IS NOT NULL AND sales > 0
  AND region IS NOT NULL AND region != '';

-- 2.4 清洗结果汇总
-- OUTPUT: quality_summary.csv
SELECT
    (SELECT COUNT(*) FROM retail_orders_raw) AS raw_rows,
    (SELECT COUNT(*) FROM retail_orders_dedup) AS after_dedup_rows,
    (SELECT COUNT(*) FROM retail_orders_raw) - (SELECT COUNT(*) FROM retail_orders_dedup) AS duplicate_rows,
    (SELECT COUNT(*) FROM retail_orders_raw WHERE unit_price IS NULL OR unit_price = '') AS missing_price_rows,
    (SELECT COUNT(*) FROM retail_orders_raw WHERE region IS NULL OR region = '') AS missing_region_rows,
    (SELECT COUNT(*) FROM retail_orders_raw WHERE quantity <= 0) AS negative_qty_rows,
    (SELECT COUNT(*) FROM retail_orders_raw WHERE discount < 0 OR discount > 0.6) AS discount_anomaly_rows,
    (SELECT COUNT(*) FROM retail_orders_clean) AS clean_rows;

-- 2.5 导出清洗后的数据(可直接用于 Excel 透视表 / Power BI)
-- OUTPUT: retail_orders_clean.csv
SELECT * FROM retail_orders_clean;
