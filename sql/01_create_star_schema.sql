
USE Retail_Sales_DWH;

-- 1. Customer Dimension
CREATE TABLE IF NOT EXISTS Dim_Customer (
    customer_key INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL UNIQUE,
    customer_name VARCHAR(100),
    email VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(100),
    registration_date DATE
);

-- 2. Product Dimension
CREATE TABLE IF NOT EXISTS Dim_Product (
    product_key INT AUTO_INCREMENT PRIMARY KEY,
    product_id VARCHAR(20) NOT NULL UNIQUE,
    product_name VARCHAR(150),
    category VARCHAR(100),
    unit_price DECIMAL(12,2),
    supplier_name VARCHAR(150)
);

-- 3. Store Dimension
CREATE TABLE IF NOT EXISTS Dim_Store (
    store_key INT AUTO_INCREMENT PRIMARY KEY,
    store_id VARCHAR(20) NOT NULL UNIQUE,
    store_name VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(100),
    store_manager VARCHAR(100)
);

-- 4. Date Dimension
CREATE TABLE IF NOT EXISTS Dim_Date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    day INT,
    month INT,
    month_name VARCHAR(20),
    quarter INT,
    year INT,
    weekday_name VARCHAR(20)
);

-- 5. Sales Fact Table
CREATE TABLE IF NOT EXISTS Fact_Sales (
    sales_key BIGINT AUTO_INCREMENT PRIMARY KEY,
    transaction_id VARCHAR(30) NOT NULL,
    customer_key INT NOT NULL,
    product_key INT NOT NULL,
    store_key INT NOT NULL,
    date_key INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    discount DECIMAL(12,2) NOT NULL,
    gross_sales DECIMAL(14,2) NOT NULL,
    net_sales DECIMAL(14,2) NOT NULL,

    FOREIGN KEY (customer_key)
        REFERENCES Dim_Customer(customer_key),

    FOREIGN KEY (product_key)
        REFERENCES Dim_Product(product_key),

    FOREIGN KEY (store_key)
        REFERENCES Dim_Store(store_key),

    FOREIGN KEY (date_key)
        REFERENCES Dim_Date(date_key)
);
