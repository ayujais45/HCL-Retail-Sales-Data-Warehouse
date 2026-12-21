
import pandas as pd
import pymysql
from getpass import getpass
from datetime import date, timedelta

print("=" * 55)
print("RETAIL SALES DATA WAREHOUSE")
print("DATE DIMENSION LOADING")
print("=" * 55)

# Generate every date in 2025
start_date = date(2025, 1, 1)
end_date = date(2025, 12, 31)

dates = []
current_date = start_date

while current_date <= end_date:
    dates.append((
        int(current_date.strftime("%Y%m%d")),
        current_date,
        current_date.day,
        current_date.month,
        current_date.strftime("%B"),
        (current_date.month - 1) // 3 + 1,
        current_date.year,
        current_date.strftime("%A")
    ))
    current_date += timedelta(days=1)

print("\nDate range: 2025-01-01 to 2025-12-31")
print("Date records prepared:", len(dates))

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

    cursor.execute("SELECT COUNT(*) FROM Dim_Date")
    existing_count = cursor.fetchone()[0]

    if existing_count == 0:
        query = """
            INSERT INTO Dim_Date
            (date_key, full_date, day, month, month_name,
             quarter, year, weekday_name)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.executemany(query, dates)
        connection.commit()

        print("Date records inserted:", cursor.rowcount)
    else:
        print("Date dimension already contains data. Skipping.")

    cursor.execute("SELECT COUNT(*) FROM Dim_Date")
    print("Total records in Dim_Date:", cursor.fetchone()[0])

    cursor.execute("""
        SELECT MIN(full_date), MAX(full_date)
        FROM Dim_Date
    """)
    result = cursor.fetchone()

    print("First date:", result[0])
    print("Last date:", result[1])

    print("\nDate dimension loading completed!")

except Exception as error:
    if connection:
        connection.rollback()
    print("\nError while loading date dimension:", error)

finally:
    if cursor:
        cursor.close()

    if connection:
        connection.close()

    print("\nMySQL connection closed.")
