# ============================================================
# EXPORT DATA FOR POWER BI
# Project: Retail Sales & Customer Analytics
# ============================================================

import sqlite3
import pandas as pd
from pathlib import Path

print("\nPOWER BI DATA EXPORT")
print("=" * 60)

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = PROJECT_DIR / "output" / "retail_analytics.db"
OUTPUT_PATH = PROJECT_DIR / "output" / "PowerBI_Retail_Transactions.csv"

# Check database
if not DATABASE_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DATABASE_PATH}")

print("\nConnecting to SQLite database...")

# Export data
with sqlite3.connect(DATABASE_PATH) as connection:

    print("Reading retail_transactions table...")

    df = pd.read_sql_query(
        "SELECT * FROM retail_transactions",
        connection
    )

# Validate exported data
print("\nDATA VALIDATION")
print("-" * 60)

print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")

print("\nColumn Names:")
print(df.columns.tolist())

if df.empty:
    raise ValueError("The exported dataset is empty.")

if df.isnull().sum().sum() > 0:
    print("\nWarning: Missing values detected.")
    print(df.isnull().sum()[df.isnull().sum() > 0])
else:
    print("\nMissing Values: 0")

# Export CSV
print("\nExporting CSV file...")

df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8-sig"
)

print(f"\nCSV saved successfully:")
print(OUTPUT_PATH)

print("\nEXPORT COMPLETED")
print("=" * 60)
print(f"Total Rows: {len(df):,}")
print(f"Total Columns: {len(df.columns)}")
print("File: PowerBI_Retail_Transactions.csv")