
import pymysql
from getpass import getpass

print("RETAIL SALES DATA WAREHOUSE")
print("PYTHON - MYSQL CONNECTION TEST")

username = input("Enter MySQL username: ")
password = getpass("Enter MySQL password: ")

try:
    connection = pymysql.connect(
        host="localhost",
        user=username,
        password=password,
        database="Retail_Sales_DWH"
    )

    print("\nSuccessfully connected to MySQL!")

    cursor = connection.cursor()
    cursor.execute("SELECT DATABASE(), VERSION()")

    result = cursor.fetchone()

    print("Database:", result[0])
    print("MySQL Version:", result[1])

    cursor.close()
    connection.close()

    print("Connection closed successfully.")

except pymysql.MySQLError as error:
    print("Connection failed:", error)
