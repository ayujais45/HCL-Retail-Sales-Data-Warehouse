# Retail Sales Data Warehouse

A data engineering project focused on building a Retail Sales Data Warehouse using Python, Pandas and MySQL. The project transforms raw retail datasets into structured, validated data for business analysis and reporting.

## Project Overview

The Retail Sales Data Warehouse integrates four datasets:

- Customer Details
- Product Details
- Store Details
- Sales Transactions

The data is explored, cleaned, validated and loaded into a MySQL database using a Star Schema. The warehouse supports business analysis such as revenue calculation, product performance, customer purchasing patterns and store-wise sales.

## Objectives

- Explore and understand raw retail datasets.
- Identify missing values, duplicate records and invalid data.
- Clean and validate datasets using Python and Pandas.
- Design a Star Schema for the retail data warehouse.
- Create and populate dimension and fact tables in MySQL.
- Perform SQL-based business analysis.
- Prepare data for dashboard reporting.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and automation |
| Pandas | Data exploration and cleaning |
| MySQL | Data warehouse and storage |
| SQL | Data loading, validation and analysis |
| VS Code | Development environment |
| Power BI / Excel | Reporting and visualization |

## Data Warehouse Architecture

```mermaid
flowchart TD
    A["Source Datasets<br/>Customers, Products,<br/>Stores, Sales"]
    B["Raw Data Storage"]
    C["Data Exploration<br/>Python and Pandas"]
    D["Data Cleaning<br/>and Validation"]
    E["Cleaned Datasets"]
    R["Rejected Records"]
    F[("MySQL Data Warehouse")]
    G["Dimension Tables<br/>Customer, Product,<br/>Store, Date"]
    H["Fact Sales Table"]
    I["SQL Business Analysis"]
    J["Reporting Layer<br/>Power BI / Excel"]

    A --> B --> C --> D
    D --> E
    D --> R
    E --> F
    F --> G
    F --> H
    G --> H
    H --> I --> J
```

## Project Structure

```text
HCL-Day01-Retail-Sales-Data-Warehouse/
│
├── data/
│   ├── raw/
│   ├── cleaned/
│   └── rejected/
│
├── python/
│   ├── 01_mysql_connection.py
│   ├── 02_data_exploration.py
│   ├── 03_data_quality_checks.py
│   ├── 04_data_cleaning.py
│   ├── 05_load_dimensions.py
│   ├── 06_load_date_dimension.py
│   └── 07_load_fact_sales.py
│
├── sql/
│   ├── 01_create_star_schema.sql
│   ├── 02_validate_star_schema.sql
│   └── 03_business_analysis.sql
│
├── documentation/
├── screenshots/
├── dashboard/
├── .gitignore
└── README.md
```

## Data Processing and Cleaning

The raw datasets were explored using Pandas to identify data quality issues.

The cleaning process included:

- Removing duplicate customer, product and store IDs.
- Removing exact duplicate sales records.
- Handling missing mandatory transaction values by rejecting affected records.
- Identifying invalid prices, quantities and discounts.
- Validating customer, product and store references.
- Separating rejected records for further inspection.
- Calculating gross sales and net sales.

**Net Sales Formula:**

`Net Sales = (Quantity × Unit Price) - Discount`

## Data Cleaning Results

| Dataset | Original Records | Final Valid Records | Rejected |
|---|---:|---:|---:|
| Customers | 103 | 100 | 3 removed as duplicates |
| Products | 52 | 49 | 1 invalid record; 2 duplicates removed |
| Stores | 16 | 15 | 1 duplicate removed |
| Sales | 1005 | 970 | 30 rejected; 5 exact duplicates removed |

*Note: Duplicate records removed and rejected records are reported separately.*

## Star Schema Design

The warehouse uses a Star Schema consisting of four dimension tables and one fact table.

### Dimension Tables

| Table | Description |
|---|---|
| Dim_Customer | Customer details |
| Dim_Product | Product details and categories |
| Dim_Store | Store information |
| Dim_Date | Date-related attributes |

### Fact Table

**Fact_Sales**

Contains transaction-level sales information, including:

- Transaction ID
- Customer, product, store and date keys
- Quantity
- Unit price
- Discount
- Gross sales
- Net sales

The fact table uses foreign keys to connect to the four dimension tables.

## Database Loading Results

The following records were successfully loaded into MySQL:

| Table | Records Loaded |
|---|---:|
| Dim_Customer | 100 |
| Dim_Product | 49 |
| Dim_Store | 15 |
| Dim_Date | 365 |
| Fact_Sales | 970 |

The date dimension covers the calendar year 2025.

## Sales Summary

Based on the successfully loaded fact records:

| Metric | Result |
|---|---:|
| Total fact records | 970 |
| Total quantity sold | 2,943 |
| Total gross sales | 3,187,870.00 |
| Total discounts | 37,875.85 |
| Total net sales | 3,149,994.15 |

## Business Analysis

The warehouse supports SQL queries for:

- Total sales revenue.
- Number of sales records.
- Top-selling products.
- Highest-value customers.
- Monthly sales revenue.
- Store-wise revenue.
- Category-wise sales performance.
- Average transaction value.
- Customers with no purchases.
- Products that were never sold.
- Store-wise discount analysis.
- Highest-revenue month.

## Setup and Execution

### 1. Clone the repository

```bash
git clone https://github.com/ayujais45/HCL-Retail-Sales-Data-Warehouse.git
cd HCL-Retail-Sales-Data-Warehouse
```

### 2. Install dependencies

Make sure Python and MySQL Server are installed.

```bash
pip install pandas pymysql
```

### 3. Add the source datasets

Place the four original CSV files inside:

```text
data/raw/
```

The expected filenames are:

- customer_details.csv
- product_details.csv
- store_details.csv
- sales_transactions.csv

The datasets are not included in this repository by default. Obtain them from the authorized project source.

### 4. Create the database

Open MySQL Workbench and execute:

```sql
CREATE DATABASE Retail_Sales_DWH;
```

### 5. Execute the Python scripts

Run the scripts in the following order from the project root:

```bash
python python/01_mysql_connection.py
python python/02_data_exploration.py
python python/03_data_quality_checks.py
python python/04_data_cleaning.py
python python/05_load_dimensions.py
python python/06_load_date_dimension.py
python python/07_load_fact_sales.py
```

Configure your MySQL connection credentials when prompted.

### 6. Create and validate the schema

Execute the SQL scripts in MySQL Workbench:

```text
sql/01_create_star_schema.sql
sql/02_validate_star_schema.sql
```

Business analysis queries are available in:

```text
sql/03_business_analysis.sql
```

## Validation

The project includes validation of:

- Duplicate dimension IDs.
- Missing and invalid transaction values.
- Customer, product and store relationships.
- Net sales calculations.
- Database record counts.

All 970 valid sales records passed the relationship and net sales calculation checks during validation.

## Team Project

This project was developed collaboratively as part of the HCL Data Engineering Hackathon.

The work includes data exploration, data quality assessment, data cleaning, warehouse architecture, database development, data loading, SQL analysis and reporting.


**Project:** Retail Sales Data Warehouse Development  
**Domain:** Data Engineering  
**Tools:** Python, Pandas, MySQL and SQL  
**Database:** Retail_Sales_DWH
