import pandas as pd
import sqlite3

from pathlib import Path


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_PATH = BASE_DIR / "dataset" / "online_retail.xlsx"

OUTPUT_DIR = BASE_DIR / "output"

DB_PATH = OUTPUT_DIR / "retail_analytics.db"

POWER_BI_PATH = OUTPUT_DIR / "PowerBI_Retail_Transactions.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# LOAD EXCEL DATA
# ==================================================

print("\nDATA CLEANING")
print("=" * 60)

print("\nLoading Excel workbook...")

excel_file = pd.ExcelFile(EXCEL_PATH)

print("\nAvailable Sheets:")
print(excel_file.sheet_names)

dataframes = []

for sheet in excel_file.sheet_names:

    print(f"\nReading sheet: {sheet}")

    sheet_df = pd.read_excel(
        EXCEL_PATH,
        sheet_name=sheet
    )

    sheet_df.columns = sheet_df.columns.str.strip()

    print(f"Rows: {len(sheet_df):,}")

    dataframes.append(sheet_df)


# ==================================================
# COMBINE DATASETS
# ==================================================

print("\nCombining datasets...")

df = pd.concat(
    dataframes,
    ignore_index=True
)

print(f"Combined Rows: {len(df):,}")
print(f"Combined Columns: {len(df.columns)}")


# ==================================================
# STANDARDIZE COLUMN NAMES
# ==================================================

print("\nStandardizing column names...")

df.columns = df.columns.str.strip()
df.rename(columns={"Invoie": "Invoice"}, inplace=True)
expected_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country"
]

missing_columns = [
    column
    for column in expected_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

df = df[expected_columns].copy()


# ==================================================
# CLEAN TEXT COLUMNS
# ==================================================

print("\nCleaning text columns...")

df["Invoice"] = df["Invoice"].astype("string").str.strip()

df["StockCode"] = df["StockCode"].astype("string").str.strip()

df["Description"] = (
    df["Description"]
    .astype("string")
    .str.strip()
)

df["Country"] = (
    df["Country"]
    .astype("string")
    .str.strip()
)

# Create standardized product descriptions.

df["Description_Clean"] = (
    df["Description"]
    .str.upper()
    .str.strip()
)


# ==================================================
# CONVERT DATA TYPES
# ==================================================

print("\nConverting data types...")

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="raise"
).astype("int64")

df["Price"] = pd.to_numeric(
    df["Price"],
    errors="raise"
).astype("float64")

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="raise"
).astype("int64")

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    dayfirst=True,
    errors="raise"
)


# ==================================================
# HANDLE MISSING VALUES
# ==================================================

print("\nChecking missing values...")

print(df.isnull().sum())

# Missing descriptions are retained.
# No rows are removed because of missing descriptions.


# ==================================================
# DUPLICATE CHECK
# ==================================================

print("\nChecking duplicate records...")

duplicate_count = df.duplicated().sum()

print(f"Duplicate Rows Found: {duplicate_count:,}")

# Duplicate rows are retained because they may represent
# legitimate repeated transaction lines.


# ==================================================
# NEGATIVE AND ZERO VALUE CHECK
# ==================================================

print("\nChecking unusual values...")

negative_quantity = (df["Quantity"] < 0).sum()

zero_price = (df["Price"] == 0).sum()

negative_price = (df["Price"] < 0).sum()

print(f"Negative Quantity Rows: {negative_quantity:,}")
print(f"Zero Price Rows: {zero_price:,}")
print(f"Negative Price Rows: {negative_price:,}")

# Negative quantities are retained as returns.
# Zero prices are retained for samples and adjustments.
# Negative prices are retained for special adjustments.


# ==================================================
# REVENUE CALCULATION
# ==================================================

print("\nCalculating revenue...")

df["Revenue"] = df["Quantity"] * df["Price"]


# ==================================================
# TRANSACTION CLASSIFICATION
# ==================================================

print("\nClassifying transactions...")

special_transaction_types = {
    "POST": "Postage",
    "M": "Manual Adjustment",
    "D": "Discount",
    "S": "Sample",
    "B": "Bad Debt Adjustment"
}


def classify_transaction(row):

    stock_code = row["StockCode"]
    quantity = row["Quantity"]

    if stock_code in special_transaction_types:
        return special_transaction_types[stock_code]

    if quantity < 0:
        return "Return"

    return "Product Sale"


df["TransactionType"] = df.apply(
    classify_transaction,
    axis=1
)

df["IsReturn"] = (
    df["TransactionType"] == "Return"
).astype("int64")


# ==================================================
# DATE FEATURES
# ==================================================

print("\nCreating date features...")

df["Year"] = df["InvoiceDate"].dt.year

df["Month"] = df["InvoiceDate"].dt.month

df["MonthName"] = df["InvoiceDate"].dt.month_name()

df["InvoiceYearMonth"] = (
    df["InvoiceDate"].dt.to_period("M").astype(str)
)


# ==================================================
# REORDER COLUMNS
# ==================================================

final_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country",
    "Revenue",
    "Description_Clean",
    "Year",
    "Month",
    "MonthName",
    "InvoiceYearMonth",
    "IsReturn",
    "TransactionType"
]

df = df[final_columns].copy()


# ==================================================
# FINAL DATA VALIDATION
# ==================================================

print("\nFINAL DATA VALIDATION")
print("=" * 60)

print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")

print("\nMissing Values:")
print(df.isnull().sum())

print("\nTransaction Types:")
print(df["TransactionType"].value_counts())

print("\nData Types:")
print(df.dtypes)


# ==================================================
# SAVE CLEANED DATA TO SQLITE
# ==================================================

print("\nSaving data to SQLite database...")

connection = sqlite3.connect(DB_PATH)

df.to_sql(
    "retail_transactions",
    connection,
    if_exists="replace",
    index=False,
    chunksize=50000
)

connection.close()

print(f"Database saved: {DB_PATH}")


# ==================================================
# EXPORT POWER BI CSV
# ==================================================

print("\nExporting Power BI dataset...")

df.to_csv(
    POWER_BI_PATH,
    index=False,
    encoding="utf-8-sig"
)

print(f"Power BI CSV saved: {POWER_BI_PATH}")


# ==================================================
# FINAL SUMMARY
# ==================================================

print("\nDATA CLEANING COMPLETED")
print("=" * 60)

print(f"Total Rows: {len(df):,}")
print(f"Total Columns: {len(df.columns)}")

print(f"Duplicate Rows Retained: {duplicate_count:,}")
print(f"Missing Descriptions Retained: {df['Description'].isna().sum():,}")

print("\nOutput Files:")
print("- retail_analytics.db")
print("- PowerBI_Retail_Transactions.csv")

print("\nAll cleaning and export steps completed successfully.")