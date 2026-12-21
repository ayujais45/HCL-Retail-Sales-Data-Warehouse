/* Check record counts */

USE Retail_Sales_DWH;

SELECT 'Dim_Customer' AS table_name, COUNT(*) AS total_records
FROM Dim_Customer
UNION ALL
SELECT 'Dim_Product', COUNT(*) FROM Dim_Product
UNION ALL
SELECT 'Dim_Store', COUNT(*) FROM Dim_Store
UNION ALL
SELECT 'Dim_Date', COUNT(*) FROM Dim_Date
UNION ALL
SELECT 'Fact_Sales', COUNT(*) FROM Fact_Sales;

/* Verify foreign-key relationships*/

SELECT
    COUNT(*) AS total_sales,
    SUM(c.customer_key IS NULL) AS missing_customers,
    SUM(p.product_key IS NULL) AS missing_products,
    SUM(s.store_key IS NULL) AS missing_stores,
    SUM(d.date_key IS NULL) AS missing_dates
FROM Fact_Sales f
LEFT JOIN Dim_Customer c ON f.customer_key = c.customer_key
LEFT JOIN Dim_Product p ON f.product_key = p.product_key
LEFT JOIN Dim_Store s ON f.store_key = s.store_key
LEFT JOIN Dim_Date d ON f.date_key = d.date_key;

/* Verify sales calculations*/

SELECT
    COUNT(*) AS total_records,
    SUM(gross_sales) AS gross_sales,
    SUM(discount) AS total_discount,
    SUM(net_sales) AS net_sales,
    SUM(
        CASE
            WHEN ABS(net_sales - (gross_sales - discount)) > 0.01
            THEN 1 ELSE 0
        END
    ) AS calculation_errors
FROM Fact_Sales;