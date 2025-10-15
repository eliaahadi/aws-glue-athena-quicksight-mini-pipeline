-- Switch to the database CloudFormation created
USE "elia-demo_db"; -- replace with your actual output

-- Peek raw
SELECT * FROM "orders_raw" LIMIT 10;

-- Peek curated (Parquet, partitioned)
SELECT * FROM "orders_curated" LIMIT 10;

-- Basic rollups
-- Revenue by day
SELECT order_date, SUM(revenue) AS revenue
FROM orders_curated
GROUP BY order_date
ORDER BY order_date;

-- Top categories
SELECT category, SUM(revenue) AS revenue
FROM orders_curated
GROUP BY category
ORDER BY revenue DESC;

-- Country mix
SELECT country, ROUND(SUM(revenue),2) AS revenue, COUNT(DISTINCT customer_id) AS customers
FROM orders_curated
GROUP BY country
ORDER BY revenue DESC;

-- Partition pruning example (faster)
SELECT order_year, order_month, SUM(revenue) AS revenue
FROM orders_curated
WHERE order_year = 2025 AND order_month = 10
GROUP BY order_year, order_month;