-- 03 核心指标计算 (MySQL 8.0+ 语法)

-- 3.1 整体经营 KPI
-- OUTPUT: kpi_overall.csv
SELECT
    COUNT(*) AS order_lines,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / NULLIF(SUM(sales), 0), 2) AS profit_margin_pct,
    ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2) AS avg_order_value,
    ROUND(AVG(discount) * 100, 2) AS avg_discount_pct,
    ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM retail_orders_clean;

-- 3.2 月度趋势
-- OUTPUT: kpi_monthly.csv
SELECT substr(order_date, 1, 7) AS month,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(SUM(profit) * 100.0 / NULLIF(SUM(sales), 0), 2) AS profit_margin_pct
FROM retail_orders_clean
GROUP BY substr(order_date, 1, 7)
ORDER BY month;

-- 3.3 品类维度
-- OUTPUT: kpi_category.csv
SELECT category, sub_category,
       COUNT(*) AS order_lines,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(SUM(profit) * 100.0 / NULLIF(SUM(sales), 0), 2) AS profit_margin_pct,
       ROUND(AVG(discount) * 100, 2) AS avg_discount_pct,
       ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM retail_orders_clean
GROUP BY category, sub_category
ORDER BY category, profit_margin_pct;

-- 3.4 地区维度
-- OUTPUT: kpi_region.csv
SELECT region,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(SUM(profit) * 100.0 / NULLIF(SUM(sales), 0), 2) AS profit_margin_pct,
       ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM retail_orders_clean
GROUP BY region
ORDER BY sales DESC;

-- 3.5 渠道对比
-- OUTPUT: kpi_channel.csv
SELECT channel,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(SUM(profit) * 100.0 / NULLIF(SUM(sales), 0), 2) AS profit_margin_pct,
       ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM retail_orders_clean
GROUP BY channel;

-- 3.6 销售额 Top 10 商品
-- OUTPUT: kpi_top10_products.csv
SELECT product_name, category, sub_category,
       COUNT(*) AS order_lines,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit
FROM retail_orders_clean
GROUP BY product_name, category, sub_category
ORDER BY sales DESC
LIMIT 10;
