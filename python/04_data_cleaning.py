
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
REJECTED_DIR = BASE_DIR / "data" / "rejected"
DOC_DIR = BASE_DIR / "documentation"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)
DOC_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. READ SOURCE DATASETS
# --------------------------------------------------

customers = pd.read_csv(RAW_DIR / "customer_details.csv")
products = pd.read_csv(RAW_DIR / "product_details.csv")
stores = pd.read_csv(RAW_DIR / "store_details.csv")
sales = pd.read_csv(RAW_DIR / "sales_transactions.csv")


# --------------------------------------------------
# 3. STANDARDIZE TEXT FORMATTING
# --------------------------------------------------

datasets = [customers, products, stores, sales]

for df in datasets:
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

print("=" * 65)
print("RETAIL SALES DATA WAREHOUSE - DATA CLEANING")
print("=" * 65)


# --------------------------------------------------
# 4. CLEAN CUSTOMER DATA
# --------------------------------------------------

print("\nCLEANING CUSTOMERS")

customers_before = len(customers)

# Remove duplicate customer IDs
customers = customers.drop_duplicates(
    subset=["customer_id"], keep="first"
)

# Standardize city and state
customers["City"] = customers["City"].str.title()
customers["State"] = customers["State"].fillna("Unknown").str.title()

# Validate email addresses
email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

valid_email = customers["Email"].str.match(
    email_pattern, na=False
)

customers.loc[~valid_email, "Email"] = pd.NA

# Convert email to lowercase
customers["Email"] = customers["Email"].str.lower()

# Convert registration date
customers["registration_date"] = pd.to_datetime(
    customers["registration_date"], errors="coerce"
)

print("Customer rows before cleaning:", customers_before)
print("Customer rows after cleaning:", len(customers))


# --------------------------------------------------
# 5. CLEAN PRODUCT DATA
# --------------------------------------------------

print("\nCLEANING PRODUCTS")

products_before = len(products)

# Remove duplicate product IDs
products = products.drop_duplicates(
    subset=["product_id"], keep="first"
)

# Convert unit price to numeric
products["unit_price"] = pd.to_numeric(
    products["unit_price"], errors="coerce"
)

# Separate products with invalid prices
invalid_product_mask = (
    products["unit_price"].isna()
    | (products["unit_price"] <= 0)
)

rejected_products = products[invalid_product_mask].copy()
rejected_products["rejection_reason"] = "Missing or non-positive product price"

# Keep valid products
products = products[~invalid_product_mask].copy()

# Handle missing descriptive information
products["product_name"] = products["product_name"].fillna("Unknown")
products["category"] = products["category"].fillna("Unknown")

# Standardize text
products["product_name"] = products["product_name"].str.title()
products["category"] = products["category"].str.title()
products["supplier_name"] = products["supplier_name"].str.title()

print("Product rows before cleaning:", products_before)
print("Valid product rows:", len(products))
print("Rejected product rows:", len(rejected_products))


# --------------------------------------------------
# 6. CLEAN STORE DATA
# --------------------------------------------------

print("\nCLEANING STORES")

stores_before = len(stores)

# Remove duplicate store IDs
stores = stores.drop_duplicates(
    subset=["store_id"], keep="first"
)

# Handle missing manager
stores["store_manager"] = stores["store_manager"].fillna("Unknown")

# Standardize city, state and manager names
stores["store_name"] = stores["store_name"].str.title()
stores["city"] = stores["city"].str.title()
stores["state"] = stores["state"].str.title()
stores["store_manager"] = stores["store_manager"].str.title()

print("Store rows before cleaning:", stores_before)
print("Store rows after cleaning:", len(stores))


# --------------------------------------------------
# 7. CLEAN SALES TRANSACTIONS
# --------------------------------------------------

print("\nCLEANING SALES TRANSACTIONS")

sales_before = len(sales)

# Remove exact duplicate transaction rows only
sales = sales.drop_duplicates()

# Convert numeric columns
numeric_columns = ["quantity", "unit_price", "discount"]

for column in numeric_columns:
    sales[column] = pd.to_numeric(
        sales[column], errors="coerce"
    )

# Convert transaction date
sales["transaction_date"] = pd.to_datetime(
    sales["transaction_date"], errors="coerce"
)

# Calculate gross amount
sales["gross_amount"] = (
    sales["quantity"] * sales["unit_price"]
)

# Prepare rejection reasons
reasons = pd.Series("", index=sales.index, dtype="object")


def add_reason(mask, message):
    global reasons
    reasons.loc[mask] = reasons.loc[mask].apply(
        lambda current: current + "; " + message
        if current else message
    )


# Missing mandatory values
add_reason(sales["product_id"].isna(), "Missing product ID")
add_reason(sales["transaction_date"].isna(), "Missing or invalid transaction date")
add_reason(sales["quantity"].isna(), "Missing quantity")
add_reason(sales["unit_price"].isna(), "Missing unit price")
add_reason(sales["discount"].isna(), "Missing discount")
add_reason(sales["payment_mode"].isna(), "Missing payment mode")

# Invalid quantity and price
add_reason(sales["quantity"] <= 0, "Quantity must be greater than zero")
add_reason(sales["unit_price"] <= 0, "Unit price must be greater than zero")

# Invalid discount
add_reason(sales["discount"] < 0, "Negative discount")

add_reason(
    sales["discount"] > sales["gross_amount"],
    "Discount greater than gross amount"
)

# Validate customer, product and store references
valid_customer_ids = set(customers["customer_id"])
valid_product_ids = set(products["product_id"])
valid_store_ids = set(stores["store_id"])

add_reason(
    ~sales["customer_id"].isin(valid_customer_ids),
    "Unknown customer ID"
)

add_reason(
    ~sales["product_id"].isin(valid_product_ids),
    "Unknown or invalid product ID"
)

add_reason(
    ~sales["store_id"].isin(valid_store_ids),
    "Unknown store ID"
)

# Separate rejected and valid transactions
rejected_mask = reasons != ""

rejected_sales = sales[rejected_mask].copy()
rejected_sales["rejection_reason"] = reasons[rejected_mask]

cleaned_sales = sales[~rejected_mask].copy()

# Calculate net sales
cleaned_sales["net_sales"] = (
    cleaned_sales["gross_amount"] - cleaned_sales["discount"]
)

print("Sales rows before cleaning:", sales_before)
print("Sales rows after removing exact duplicates:", len(sales))
print("Valid sales rows:", len(cleaned_sales))
print("Rejected sales rows:", len(rejected_sales))


# --------------------------------------------------
# 8. SAVE CLEANED DATASETS
# --------------------------------------------------

customers.to_csv(CLEAN_DIR / "customers_cleaned.csv", index=False)
products.to_csv(CLEAN_DIR / "products_cleaned.csv", index=False)
stores.to_csv(CLEAN_DIR / "stores_cleaned.csv", index=False)
cleaned_sales.to_csv(CLEAN_DIR / "sales_cleaned.csv", index=False)


# --------------------------------------------------
# 9. SAVE REJECTED DATASETS
# --------------------------------------------------

rejected_products.to_csv(
    REJECTED_DIR / "rejected_products.csv", index=False
)

rejected_sales.to_csv(
    REJECTED_DIR / "rejected_sales.csv", index=False
)


# --------------------------------------------------
# 10. GENERATE CLEANING REPORT
# --------------------------------------------------

report = f"""
RETAIL SALES DATA WAREHOUSE
DATA CLEANING SUMMARY
=============================================

CUSTOMERS
Original rows: {customers_before}
Cleaned rows: {len(customers)}

PRODUCTS
Original rows: {products_before}
Valid rows: {len(products)}
Rejected rows: {len(rejected_products)}

STORES
Original rows: {stores_before}
Cleaned rows: {len(stores)}

SALES
Original rows: {sales_before}
Rows after exact duplicate removal: {len(sales)}
Valid rows: {len(cleaned_sales)}
Rejected rows: {len(rejected_sales)}

NET SALES FORMULA
Net Sales = (Quantity * Unit Price) - Discount

OUTPUT FILES
data/cleaned/customers_cleaned.csv
data/cleaned/products_cleaned.csv
data/cleaned/stores_cleaned.csv
data/cleaned/sales_cleaned.csv

REJECTED FILES
data/rejected/rejected_products.csv
data/rejected/rejected_sales.csv
"""

report_path = DOC_DIR / "data_cleaning_report.txt"
report_path.write_text(report, encoding="utf-8")

print("\n" + "=" * 65)
print("DATA CLEANING COMPLETED")
print("=" * 65)
print(report)
print("Cleaning report saved to:", report_path)
