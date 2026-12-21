# HCL Retail Sales Data Warehouse

## 1. Project Overview

The Retail Sales Data Warehouse project focuses on collecting, cleaning, transforming, and storing retail sales data in a structured MySQL database.

The objective is to organise customer, product, store, and sales information so that businesses can analyse sales performance and make data-driven decisions.

## 2. Technologies Used

- Python
- Pandas
- MySQL 8.0
- PyMySQL
- SQL
- PowerShell
- Visual Studio Code
- MySQL Workbench

## 3. Dataset Overview

The project uses four datasets:

1. Customer Details
2. Product Details
3. Store Details
4. Sales Transactions

## 4. Data Exploration and Cleaning

Python and Pandas were used to explore the raw datasets and identify data quality issues, including:

- Missing values
- Duplicate records
- Invalid email addresses
- Negative prices and discounts
- Invalid transaction dates
- Missing or invalid product, customer, and store references

The datasets were cleaned, and invalid records were separated into rejected-data files for review.

### Cleaning Results

| Dataset | Original Records | Valid Records |
|---|---:|---:|
| Customers | 103 | 100 |
| Products | 52 | 49 |
| Stores | 16 | 15 |
| Sales | 1,005 | 970 |

## 5. Data Warehouse Design

A Star Schema was implemented in MySQL using five tables:

### Dimension Tables
- Dim_Customer
- Dim_Product
- Dim_Store
- Dim_Date

### Fact Table
- Fact_Sales

The Fact_Sales table connects to all four dimension tables using foreign keys and generated surrogate keys.

## 6. Data Loading Results

The cleaned data was loaded into the Retail_Sales_DWH database.

| Table | Records Loaded |
|---|---:|
| Dim_Customer | 100 |
| Dim_Product | 49 |
| Dim_Store | 15 |
| Dim_Date | 365 |
| Fact_Sales | 970 |

## 7. Sales Summary

The loaded sales data produced the following aggregate results:

- Total quantity sold: 2,943
- Gross sales: 3,187,870.00
- Total discounts: 37,875.85
- Net sales: 3,149,994.15

## 8. Data Validation

Validation was performed to check:

- Duplicate dimension IDs
- Missing customer, product, and store references
- Net sales calculation accuracy
- Successful loading of records into MySQL

The cleaned sales dataset contained 970 valid records, and all 970 were successfully inserted into Fact_Sales.

## 9. Project Status

The following development activities have been completed:

- Project setup
- Dataset exploration
- Data quality checks
- Data cleaning
- Star schema creation
- Dimension loading
- Fact table loading
- Initial SQL business analysis

Further activities include completing business analysis queries, dashboard development, and final project presentation.

## 10. Conclusion

The project successfully establishes a retail sales data warehouse using Python, Pandas, and MySQL. It transforms raw retail datasets into structured, cleaned, and relational data that can support business analysis and reporting.