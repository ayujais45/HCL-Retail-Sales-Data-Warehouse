
import pandas as pd
from pathlib import Path

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "documentation"

REPORT_DIR.mkdir(exist_ok=True)

datasets = {
    "Customers": "customer_details.csv",
    "Products": "product_details.csv",
    "Sales": "sales_transactions.csv",
    "Stores": "store_details.csv"
}

report = []

print("=" * 60)
print("RETAIL SALES DATA WAREHOUSE")
print("DATA EXPLORATION REPORT")
print("=" * 60)

for name, filename in datasets.items():

    file_path = RAW_DIR / filename

    print(f"\n\n{'=' * 50}")
    print(f"DATASET: {name}")
    print("=" * 50)

    if not file_path.exists():
        print(f"ERROR: {filename} not found!")
        continue

    try:
        df = pd.read_csv(file_path, low_memory=False)

        print("\n1. Dataset dimensions")
        print("Rows:", df.shape[0])
        print("Columns:", df.shape[1])

        print("\n2. Column names")
        print(df.columns.tolist())

        print("\n3. Data types")
        print(df.dtypes)

        print("\n4. Missing values")
        print(df.isnull().sum())

        print("\n5. Duplicate rows")
        print(df.duplicated().sum())

        print("\n6. First five records")
        print(df.head().to_string())

        print("\n7. Statistical summary")
        print(df.describe(include="all").to_string())

        report.extend([
            f"\n{'=' * 50}",
            f"DATASET: {name}",
            f"Rows: {df.shape[0]}",
            f"Columns: {df.shape[1]}",
            f"Column names: {df.columns.tolist()}",
            f"\nData types:\n{df.dtypes}",
            f"\nMissing values:\n{df.isnull().sum()}",
            f"Duplicate rows: {df.duplicated().sum()}",
            f"\nStatistical summary:\n{df.describe(include='all')}"
        ])

    except Exception as error:
        print("ERROR:", error)
        report.append(f"{name}: ERROR - {error}")

# Save report
report_file = REPORT_DIR / "data_exploration_report.txt"
report_file.write_text("\n".join(report), encoding="utf-8")

print("\n" + "=" * 60)
print("EXPLORATION COMPLETED")
print("Report saved to:", report_file)
print("=" * 60)
