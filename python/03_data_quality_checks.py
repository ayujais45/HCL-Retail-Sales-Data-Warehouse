
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

customers = pd.read_csv(RAW_DIR / "customer_details.csv")
products = pd.read_csv(RAW_DIR / "product_details.csv")
sales = pd.read_csv(RAW_DIR / "sales_transactions.csv")
stores = pd.read_csv(RAW_DIR / "store_details.csv")


def show_section(title):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)


def show_duplicate_ids(df, column, dataset_name):
    show_section(f"DUPLICATE {column.upper()} IN {dataset_name.upper()}")

    duplicates = df[df.duplicated(subset=[column], keep=False)]

    if duplicates.empty:
        print("No duplicate IDs found.")
    else:
        print(duplicates.sort_values(column).to_string(index=False))


# 1. Duplicate IDs
show_duplicate_ids(customers, "customer_id", "Customers")
show_duplicate_ids(products, "product_id", "Products")
show_duplicate_ids(stores, "store_id", "Stores")
show_duplicate_ids(sales, "transaction_id", "Sales")


# 2. Invalid product prices
show_section("INVALID PRODUCT PRICES")
print(products[products["unit_price"] <= 0].to_string(index=False))


# 3. Invalid sales values
show_section("INVALID SALES QUANTITIES")
print(sales[sales["quantity"] <= 0].to_string(index=False))

show_section("INVALID SALES UNIT PRICES")
print(sales[sales["unit_price"] <= 0].to_string(index=False))

show_section("NEGATIVE DISCOUNTS")
print(sales[sales["discount"] < 0].to_string(index=False))

show_section("DISCOUNTS GREATER THAN GROSS AMOUNT")
gross_amount = sales["quantity"] * sales["unit_price"]
print(
    sales[sales["discount"] > gross_amount]
    .assign(gross_amount=gross_amount)
    .to_string(index=False)
)


# 4. Invalid email addresses
show_section("INVALID CUSTOMER EMAILS")
email = customers["Email"].fillna("").astype(str).str.strip()
valid_email = email.str.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
print(customers[~valid_email].to_string(index=False))


# 5. Invalid transaction dates
show_section("INVALID TRANSACTION DATES")
parsed_dates = pd.to_datetime(sales["transaction_date"], errors="coerce")
print(sales[parsed_dates.isna()].to_string(index=False))


# 6. Foreign-key checks
show_section("SALES REFERENCING UNKNOWN CUSTOMERS")
unknown_customers = sales[~sales["customer_id"].isin(customers["customer_id"])]
print(unknown_customers.to_string(index=False))

show_section("SALES REFERENCING UNKNOWN PRODUCTS")
unknown_products = sales[~sales["product_id"].isin(products["product_id"])]
print(unknown_products.to_string(index=False))

show_section("SALES REFERENCING UNKNOWN STORES")
unknown_stores = sales[~sales["store_id"].isin(stores["store_id"])]
print(unknown_stores.to_string(index=False))


# 7. Summary
show_section("DATA QUALITY CHECKS COMPLETED")
print("Customer rows:", len(customers))
print("Product rows:", len(products))
print("Sales rows:", len(sales))
print("Store rows:", len(stores))
print("\nReview the records above before deciding how to clean them.")
