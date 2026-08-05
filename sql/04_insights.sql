-- 04 业务洞察: 定位问题并支撑建议 (MySQL 8.0+ 语法)

-- 4.1 各子品类: 折扣率 vs 利润率
-- OUTPUT: insight_discount_margin.csv
SELECT category, sub_category,
       ROUND(AVG(discount) * 100, 2) AS avg_discount_pct,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(SUM(profit) * 100.0 / NULLIF(SUM(sales), 0), 2) AS profit_margin_pct
FROM retail_orders_clean
GROUP BY category, sub_category
ORDER BY profit_margin_pct;

-- 4.2 亏损子品类
-- OUTPUT: insight_loss_subs.csv
SELECT category, sub_category,
       COUNT(*) AS order_lines,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(AVG(discount) * 100, 2) AS avg_discount_pct
FROM retail_orders_clean
GROUP BY category, sub_category
HAVING SUM(profit) < 0
ORDER BY profit;

-- 4.3 各地区退货率
-- OUTPUT: insight_return_by_region.csv
SELECT region,
       COUNT(*) AS order_lines,
       SUM(return_flag) AS returns,
       ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM retail_orders_clean
GROUP BY region
ORDER BY return_rate_pct DESC;

-- 4.4 地区 x 品类退货率(Top 10, 用于定位高退货组合)
-- OUTPUT: insight_return_region_category.csv
SELECT region, category,
       COUNT(*) AS order_lines,
       ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM retail_orders_clean
GROUP BY region, category
HAVING COUNT(*) >= 50
ORDER BY return_rate_pct DESC
LIMIT 10;

-- 4.5 销售月度峰值(大促季节)
-- OUTPUT: insight_monthly_peak.csv
SELECT substr(order_date, 1, 7) AS month,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(sales) * 100.0 / (SELECT SUM(sales) FROM retail_orders_clean), 2) AS sales_share_pct
FROM retail_orders_clean
GROUP BY substr(order_date, 1, 7)
ORDER BY sales DESC
LIMIT 3;
