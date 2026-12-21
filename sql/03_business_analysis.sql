
USE Retail_Sales_DWH;

-- 1. Monthly Sales Analysis
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(f.sales_key) AS total_sales,
    SUM(f.quantity) AS total_quantity,
    SUM(f.gross_sales) AS gross_revenue,
    SUM(f.discount) AS total_discount,
    SUM(f.net_sales) AS net_revenue
FROM Fact_Sales f
JOIN Dim_Date d
    ON f.date_key = d.date_key
GROUP BY
    d.year,
    d.month,
    d.month_name
ORDER BY
    d.year,
    d.month;



-- 2. Top-Selling Products

SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(f.quantity) AS total_quantity_sold,
    COUNT(f.sales_key) AS total_sales,
    SUM(f.net_sales) AS total_revenue
FROM Fact_Sales f
JOIN Dim_Product p
    ON f.product_key = p.product_key
GROUP BY
    p.product_id,
    p.product_name,
    p.category
ORDER BY
    total_quantity_sold DESC
LIMIT 10;



-- 3. Store Revenue Analysis

SELECT
    s.store_id,
    s.store_name,
    s.city,
    s.state,
    COUNT(f.sales_key) AS total_sales,
    SUM(f.quantity) AS total_quantity_sold,
    SUM(f.net_sales) AS total_revenue
FROM Fact_Sales f
JOIN Dim_Store s
    ON f.store_key = s.store_key
GROUP BY
    s.store_id,
    s.store_name,
    s.city,
    s.state
ORDER BY
    total_revenue DESC;



-- 4. Product Category Performance

SELECT
    p.category,
    COUNT(f.sales_key) AS total_sales,
    SUM(f.quantity) AS total_quantity_sold,
    SUM(f.gross_sales) AS gross_revenue,
    SUM(f.discount) AS total_discount,
    SUM(f.net_sales) AS net_revenue
FROM Fact_Sales f
JOIN Dim_Product p
    ON f.product_key = p.product_key
GROUP BY
    p.category
ORDER BY
    net_revenue DESC;

USE Retail_Sales_DWH;

SELECT 'Dim_Customer' AS table_name, COUNT(*) AS total
FROM Dim_Customer
UNION ALL
SELECT 'Dim_Product', COUNT(*) FROM Dim_Product
UNION ALL
SELECT 'Dim_Store', COUNT(*) FROM Dim_Store
UNION ALL
SELECT 'Dim_Date', COUNT(*) FROM Dim_Date
UNION ALL
SELECT 'Fact_Sales', COUNT(*) FROM Fact_Sales;