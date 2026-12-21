
import pandas as pd
import pymysql
from getpass import getpass

print("=" * 55)
print("RETAIL SALES DATA WAREHOUSE")
print("DIMENSION DATA LOADING")
print("=" * 55)

# Read cleaned datasets
customers = pd.read_csv("data/cleaned/customers_cleaned.csv")
products = pd.read_csv("data/cleaned/products_cleaned.csv")
stores = pd.read_csv("data/cleaned/stores_cleaned.csv")

print("\nCustomers found:", len(customers))
print("Products found:", len(products))
print("Stores found:", len(stores))

username = input("\nEnter MySQL username: ")
password = getpass("Enter MySQL password: ")

connection = None
cursor = None

try:
    connection = pymysql.connect(
        host="localhost",
        user=username,
        password=password,
        database="Retail_Sales_DWH"
    )

    cursor = connection.cursor()
    print("\nSuccessfully connected to MySQL!")

    # 1. Load Customer Dimension
    cursor.execute("SELECT COUNT(*) FROM Dim_Customer")

    if cursor.fetchone()[0] == 0:
        query = """
            INSERT INTO Dim_Customer
            (customer_id, customer_name, email, city, state, registration_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        records = []
        for _, row in customers.iterrows():
            reg_date = row["registration_date"]

            if pd.isna(reg_date):
                reg_date = None
            else:
                reg_date = pd.to_datetime(reg_date).date()

            records.append((
                row["customer_id"],
                row["customer_name"],
                None if pd.isna(row["Email"]) else row["Email"],
                row["City"],
                row["State"],
                reg_date
            ))

        cursor.executemany(query, records)
        connection.commit()
        print("Customers inserted:", cursor.rowcount)
    else:
        print("Customer dimension already contains data. Skipping.")

    # 2. Load Product Dimension
    cursor.execute("SELECT COUNT(*) FROM Dim_Product")

    if cursor.fetchone()[0] == 0:
        query = """
            INSERT INTO Dim_Product
            (product_id, product_name, category, unit_price, supplier_name)
            VALUES (%s, %s, %s, %s, %s)
        """

        records = [
            (
                row["product_id"],
                row["product_name"],
                row["category"],
                float(row["unit_price"]),
                row["supplier_name"]
            )
            for _, row in products.iterrows()
        ]

        cursor.executemany(query, records)
        connection.commit()
        print("Products inserted:", cursor.rowcount)
    else:
        print("Product dimension already contains data. Skipping.")

    # 3. Load Store Dimension
    cursor.execute("SELECT COUNT(*) FROM Dim_Store")

    if cursor.fetchone()[0] == 0:
        query = """
            INSERT INTO Dim_Store
            (store_id, store_name, city, state, store_manager)
            VALUES (%s, %s, %s, %s, %s)
        """

        records = [
            (
                row["store_id"],
                row["store_name"],
                row["city"],
                row["state"],
                row["store_manager"]
            )
            for _, row in stores.iterrows()
        ]

        cursor.executemany(query, records)
        connection.commit()
        print("Stores inserted:", cursor.rowcount)
    else:
        print("Store dimension already contains data. Skipping.")

    # 4. Verify dimension record counts
    print("\n========== LOADING SUMMARY ==========")

    for table in ["Dim_Customer", "Dim_Product", "Dim_Store"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table}: {cursor.fetchone()[0]} records")

    print("\nDimension loading completed successfully!")

except Exception as error:
    if connection:
        connection.rollback()
    print("\nError while loading dimensions:", error)

finally:
    if cursor:
        cursor.close()

    if connection:
        connection.close()

    print("\nMySQL connection closed.")
