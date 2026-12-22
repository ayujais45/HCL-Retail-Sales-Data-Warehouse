
import pandas as pd
import mysql.connector
from pathlib import Path
from getpass import getpass


DATA_DIR = Path(
    r"C:\Users\tejup\OneDrive\Documents\hcl_hackathon\Retail_Sales_Hackathon\datasets"
)

customers = pd.read_csv(DATA_DIR / "customer_details.csv")
products = pd.read_csv(DATA_DIR / "product_details.csv")
stores = pd.read_csv(DATA_DIR / "store_details.csv")
sales = pd.read_csv(DATA_DIR / "sales_transactions.csv")

def clean_columns(df):
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )
    return df


customers = clean_columns(customers)
products = clean_columns(products)
stores = clean_columns(stores)
sales = clean_columns(sales)

customers = customers.drop_duplicates(subset=["customer_id"])
products = products.drop_duplicates(subset=["product_id"])
stores = stores.drop_duplicates(subset=["store_id"])
sales = sales.drop_duplicates(subset=["transaction_id"])


customers["registration_date"] = pd.to_datetime(
    customers["registration_date"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
).dt.date

sales["transaction_date"] = pd.to_datetime(
    sales["transaction_date"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

for col in ["unit_price"]:
    products[col] = pd.to_numeric(products[col], errors="coerce")

for col in ["quantity", "unit_price", "discount"]:
    sales[col] = pd.to_numeric(sales[col], errors="coerce")

sales = sales.dropna(
    subset=[
        "transaction_id",
        "customer_id",
        "product_id",
        "store_id",
        "transaction_date",
        "quantity",
        "unit_price"
    ]
)

# Remove invalid quantities and prices
sales = sales[
    (sales["quantity"] > 0) &
    (sales["unit_price"] >= 0)
].copy()

# Fill missing discounts with zero
sales["discount"] = sales["discount"].fillna(0)

# Convert missing pandas values to Python None
customers = customers.astype(object).where(
    pd.notna(customers), None
)

products = products.astype(object).where(
    pd.notna(products), None
)

stores = stores.astype(object).where(
    pd.notna(stores), None
)


# --------------------------------------------------
# 4. CONNECT TO MYSQL
# --------------------------------------------------

username = input("Enter MySQL username (usually root): ")
password = getpass("Enter MySQL password: ")

connection = mysql.connector.connect(
    host="localhost",
    user=username,
    password=password,
    database="Retail_Sales_DWH"
)

cursor = connection.cursor()

print("\nMySQL connected successfully!")


# --------------------------------------------------
# 5. CREATE DIMENSION AND FACT TABLES
# --------------------------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS Dim_Customer (
    customer_key INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(20) UNIQUE,
    customer_name VARCHAR(100),
    email VARCHAR(100),
    city VARCHAR(100),
    state VARCHAR(100),
    registration_date DATE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Dim_Product (
    product_key INT AUTO_INCREMENT PRIMARY KEY,
    product_id VARCHAR(20) UNIQUE,
    product_name VARCHAR(150),
    category VARCHAR(100),
    unit_price DECIMAL(10,2),
    supplier_name VARCHAR(150)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Dim_Store (
    store_key INT AUTO_INCREMENT PRIMARY KEY,
    store_id VARCHAR(20) UNIQUE,
    store_name VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(100),
    store_manager VARCHAR(100)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Dim_Date (
    date_key INT PRIMARY KEY,
    full_date DATE UNIQUE,
    day_number INT,
    month_number INT,
    month_name VARCHAR(20),
    quarter_number INT,
    calendar_year INT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Fact_Sales (
    sales_key INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id VARCHAR(30),
    customer_key INT,
    product_key INT,
    store_key INT,
    date_key INT,
    quantity INT,
    unit_price DECIMAL(10,2),
    discount DECIMAL(10,2),
    net_sales DECIMAL(12,2),
    payment_mode VARCHAR(50),
    FOREIGN KEY (customer_key)
        REFERENCES Dim_Customer(customer_key),
    FOREIGN KEY (product_key)
        REFERENCES Dim_Product(product_key),
    FOREIGN KEY (store_key)
        REFERENCES Dim_Store(store_key),
    FOREIGN KEY (date_key)
        REFERENCES Dim_Date(date_key)
)
""")

connection.commit()

print("All tables are ready!")


# --------------------------------------------------
# 6. LOAD CUSTOMER DIMENSION
# --------------------------------------------------

customer_sql = """
INSERT INTO Dim_Customer
(customer_id, customer_name, email, city, state, registration_date)
VALUES (%s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
customer_name = VALUES(customer_name),
email = VALUES(email),
city = VALUES(city),
state = VALUES(state),
registration_date = VALUES(registration_date)
"""

customer_rows = [
    (
        str(r["customer_id"]),
        r["customer_name"],
        r["email"],
        r["city"],
        r["state"],
        r["registration_date"]
    )
    for _, r in customers.iterrows()
]

cursor.executemany(customer_sql, customer_rows)
connection.commit()

print("Customer dimension loaded!")


# --------------------------------------------------
# 7. LOAD PRODUCT DIMENSION
# --------------------------------------------------

product_sql = """
INSERT INTO Dim_Product
(product_id, product_name, category, unit_price, supplier_name)
VALUES (%s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
product_name = VALUES(product_name),
category = VALUES(category),
unit_price = VALUES(unit_price),
supplier_name = VALUES(supplier_name)
"""

product_rows = [
    (
        str(r["product_id"]),
        r["product_name"],
        r["category"],
        r["unit_price"],
        r["supplier_name"]
    )
    for _, r in products.iterrows()
]

cursor.executemany(product_sql, product_rows)
connection.commit()

print("Product dimension loaded!")


# --------------------------------------------------
# 8. LOAD STORE DIMENSION
# --------------------------------------------------

store_sql = """
INSERT INTO Dim_Store
(store_id, store_name, city, state, store_manager)
VALUES (%s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
store_name = VALUES(store_name),
city = VALUES(city),
state = VALUES(state),
store_manager = VALUES(store_manager)
"""

store_rows = [
    (
        str(r["store_id"]),
        r["store_name"],
        r["city"],
        r["state"],
        r["store_manager"]
    )
    for _, r in stores.iterrows()
]

cursor.executemany(store_sql, store_rows)
connection.commit()

print("Store dimension loaded!")


# --------------------------------------------------
# 9. POPULATE DATE DIMENSION
# --------------------------------------------------

unique_dates = sales["transaction_date"].dt.normalize().drop_duplicates()

date_sql = """
INSERT IGNORE INTO Dim_Date
(date_key, full_date, day_number, month_number,
 month_name, quarter_number, calendar_year)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""

date_rows = []

for date in unique_dates:
    date_rows.append((
        int(date.strftime("%Y%m%d")),
        date.date(),
        date.day,
        date.month,
        date.strftime("%B"),
        date.quarter,
        date.year
    ))

if date_rows:
    cursor.executemany(date_sql, date_rows)

connection.commit()

print("Date dimension populated!")


# --------------------------------------------------
# 10. GET SURROGATE KEY MAPPINGS
# --------------------------------------------------

cursor.execute("SELECT customer_id, customer_key FROM Dim_Customer")
customer_map = {
    str(k): v for k, v in cursor.fetchall()
}

cursor.execute("SELECT product_id, product_key FROM Dim_Product")
product_map = {
    str(k): v for k, v in cursor.fetchall()
}

cursor.execute("SELECT store_id, store_key FROM Dim_Store")
store_map = {
    str(k): v for k, v in cursor.fetchall()
}

cursor.execute("SELECT date_key, date_key FROM Dim_Date")
date_map = dict(cursor.fetchall())


# --------------------------------------------------
# 11. LOAD FACT SALES TABLE
# --------------------------------------------------

# Clear previous fact records so rerunning the script
# does not insert duplicate transactions.
cursor.execute("DELETE FROM Fact_Sales")

fact_sql = """
INSERT INTO Fact_Sales
(transaction_id, customer_key, product_key, store_key,
 date_key, quantity, unit_price, discount, net_sales, payment_mode)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

fact_rows = []
skipped = 0

for _, r in sales.iterrows():

    customer_id = str(r["customer_id"])
    product_id = str(r["product_id"])
    store_id = str(r["store_id"])

    date_value = r["transaction_date"].strftime("%Y%m%d")
    date_key = int(date_value)

    customer_key = customer_map.get(customer_id)
    product_key = product_map.get(product_id)
    store_key = store_map.get(store_id)
    mapped_date_key = date_map.get(date_key)

    # Skip records if dimension keys are unavailable
    if not all([
        customer_key,
        product_key,
        store_key,
        mapped_date_key
    ]):
        skipped += 1
        continue

    quantity = int(r["quantity"])
    unit_price = float(r["unit_price"])
    discount = float(r["discount"])

    gross_sales = quantity * unit_price
    net_sales = gross_sales - discount

    fact_rows.append((
        str(r["transaction_id"]),
        customer_key,
        product_key,
        store_key,
        mapped_date_key,
        quantity,
        unit_price,
        discount,
        net_sales,
        r["payment_mode"]
    ))

if fact_rows:
    cursor.executemany(fact_sql, fact_rows)

connection.commit()

print("Fact sales loaded!")


# --------------------------------------------------
# 12. VERIFY RECORD COUNTS
# --------------------------------------------------

print("\n========== DATA LOADING SUMMARY ==========")

tables = [
    "Dim_Customer",
    "Dim_Product",
    "Dim_Store",
    "Dim_Date",
    "Fact_Sales"
]

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"{table}: {count} records")

print("------------------------------------------")
print("Sales records skipped:", skipped)
print("Sales records inserted:", len(fact_rows))
print("Data loading completed successfully!")


# --------------------------------------------------
# 13. CLOSE CONNECTION
# --------------------------------------------------

cursor.close()
connection.close()

print("\nMySQL connection closed.")
