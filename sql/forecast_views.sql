-- ===================================================================
-- Sales Forecast & Variance Tracker - Database Aggregation Views
-- Time series views over Project 1 financial database
-- ===================================================================

DROP VIEW IF EXISTS monthly_revenue_overall;
DROP VIEW IF EXISTS monthly_revenue_by_region;
DROP VIEW IF EXISTS monthly_revenue_by_category;

-- 1. Monthly Revenue Overall Time Series
CREATE VIEW monthly_revenue_overall AS
SELECT 
    strftime('%Y-%m', o.order_date) AS year_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(od.net_revenue), 2) AS net_revenue,
    ROUND(SUM(od.profit), 2) AS net_profit
FROM orders o
JOIN order_details od ON o.order_id = od.order_id
WHERE o.order_status = 'Completed'
GROUP BY strftime('%Y-%m', o.order_date)
ORDER BY year_month ASC;

-- 2. Monthly Revenue by Region Time Series
CREATE VIEW monthly_revenue_by_region AS
SELECT 
    strftime('%Y-%m', o.order_date) AS year_month,
    r.region_name,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(od.net_revenue), 2) AS net_revenue,
    ROUND(SUM(od.profit), 2) AS net_profit
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN regions r ON c.region_id = r.region_id
JOIN order_details od ON o.order_id = od.order_id
WHERE o.order_status = 'Completed'
GROUP BY strftime('%Y-%m', o.order_date), r.region_name
ORDER BY year_month ASC, r.region_name ASC;

-- 3. Monthly Revenue by Category Time Series
CREATE VIEW monthly_revenue_by_category AS
SELECT 
    strftime('%Y-%m', o.order_date) AS year_month,
    p.category,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(od.net_revenue), 2) AS net_revenue,
    ROUND(SUM(od.profit), 2) AS net_profit
FROM orders o
JOIN order_details od ON o.order_id = od.order_id
JOIN products p ON od.product_id = p.product_id
WHERE o.order_status = 'Completed'
GROUP BY strftime('%Y-%m', o.order_date), p.category
ORDER BY year_month ASC, p.category ASC;
