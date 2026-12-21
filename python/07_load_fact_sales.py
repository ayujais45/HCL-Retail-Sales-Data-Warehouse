
import pandas as pd
import pymysql
from getpass import getpass

print("=" * 60)
print("RETAIL SALES DATA WAREHOUSE")
print("FACT SALES DATA LOADING")
print("=" * 60)

# 1. Read cleaned sales data
sales = pd.read_csv("data/cleaned/sales_cleaned.csv")

print("\nSales records found:", len(sales))

username = input("\nEnter MySQL username: ")
password = getpass("Enter MySQL password: ")

connection = None
cursor = None

try:
    # 2. Connect to MySQL
    connection = pymysql.connect(
        host="localhost",
        user=username,
        password=password,
        database="Retail_Sales_DWH"
    )

    cursor = connection.cursor()
    print("\nSuccessfully connected to MySQL!")

    # 3. Check whether fact table is already populated
    cursor.execute("SELECT COUNT(*) FROM Fact_Sales")
    existing_count = cursor.fetchone()[0]

    if existing_count > 0:
        print("Fact_Sales already contains records.")
        print("Loading skipped to prevent duplicate insertion.")

    else:
        # 4. Retrieve dimension key mappings
        cursor.execute("""
            SELECT customer_id, customer_key
            FROM Dim_Customer
        """)
        customer_map = dict(cursor.fetchall())

        cursor.execute("""
            SELECT product_id, product_key
            FROM Dim_Product
        """)
        product_map = dict(cursor.fetchall())

        cursor.execute("""
            SELECT store_id, store_key
            FROM Dim_Store
        """)
        store_map = dict(cursor.fetchall())

        cursor.execute("""
            SELECT full_date, date_key
            FROM Dim_Date
        """)
        date_map = {
            str(full_date): date_key
            for full_date, date_key in cursor.fetchall()
        }

        print("\nDimension mappings retrieved successfully!")

        # 5. Prepare fact records
        fact_records = []

        for _, row in sales.iterrows():

            transaction_date = pd.to_datetime(
                row["transaction_date"]
            ).strftime("%Y-%m-%d")

            customer_key = customer_map[row["customer_id"]]
            product_key = product_map[row["product_id"]]
            store_key = store_map[row["store_id"]]
            date_key = date_map[transaction_date]

            quantity = int(row["quantity"])
            unit_price = float(row["unit_price"])
            discount = float(row["discount"])
            gross_sales = float(row["gross_amount"])
            net_sales = float(row["net_sales"])

            fact_records.append((
                row["transaction_id"],
                customer_key,
                product_key,
                store_key,
                date_key,
                quantity,
                unit_price,
                discount,
                gross_sales,
                net_sales
            ))

        print("Fact records prepared:", len(fact_records))

        # 6. Insert records into Fact_Sales
        insert_query = """
            INSERT INTO Fact_Sales
            (
                transaction_id,
                customer_key,
                product_key,
                store_key,
                date_key,
                quantity,
                unit_price,
                discount,
                gross_sales,
                net_sales
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.executemany(insert_query, fact_records)
        connection.commit()

        print("Fact records inserted:", cursor.rowcount)

    # 7. Verify fact table
    cursor.execute("SELECT COUNT(*) FROM Fact_Sales")
    total_records = cursor.fetchone()[0]

    cursor.execute("""
        SELECT
            SUM(quantity),
            SUM(gross_sales),
            SUM(discount),
            SUM(net_sales)
        FROM Fact_Sales
    """)

    totals = cursor.fetchone()

    print("\n========== FACT TABLE SUMMARY ==========")
    print("Total fact records:", total_records)
    print("Total quantity:", totals[0])
    print("Total gross sales:", totals[1])
    print("Total discounts:", totals[2])
    print("Total net sales:", totals[3])

    print("\nFact sales loading completed!")

except Exception as error:
    if connection:
        connection.rollback()

    print("\nError while loading fact sales:", error)

finally:
    if cursor:
        cursor.close()

    if connection:
        connection.close()

    print("\nMySQL connection closed.")
