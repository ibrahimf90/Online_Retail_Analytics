import pandas as pd
import sqlite3
from pathlib import Path

# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "output" / "retail_analytics.db"
OUTPUT_DIR = BASE_DIR / "output" / "analysis_results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==================================================
# LOAD DATA FROM DATABASE
# ==================================================

connection = sqlite3.connect(DB_PATH)

df = pd.read_sql_query(
    "SELECT * FROM retail_transactions",
    connection
)

connection.close()

# ==================================================
# DATASET OVERVIEW
# ==================================================

print("\nDATA ANALYSIS")
print("=" * 60)

print(f"Rows: {df.shape[0]:,}")
print(f"Columns: {df.shape[1]}")

print("\nColumn Names:")
print(df.columns.tolist())

print("\nData Types:")
print(df.dtypes)

print("\nMissing Values:")
print(df.isnull().sum())

# ==================================================
# PREPARE DATA
# ==================================================

# All positive product-sale transactions.
# DOTCOM POSTAGE remains included to match overall
# sales calculations and the existing Power BI measure.

sales = df[
    (df["TransactionType"] == "Product Sale") &
    (df["Price"] > 0)
].copy()

# Exclude special stock codes from product analysis.

special_codes = ["POST", "M", "D", "S", "B", "DOT"]

product_sales = sales[
    ~sales["StockCode"].isin(special_codes)
].copy()

# Returns

returns = df[
    df["TransactionType"] == "Return"
].copy()

# Valid product transactions for customer and invoice analysis.

valid_transactions = df[
    df["TransactionType"].isin(["Product Sale", "Return"])
].copy()

# ==================================================
# SALES PERFORMANCE
# ==================================================

print("\nSALES PERFORMANCE")
print("=" * 60)

product_sales_revenue = sales["Revenue"].sum()
total_units_sold = sales["Quantity"].sum()
total_invoices = valid_transactions["Invoice"].nunique()
total_customers = valid_transactions["Customer ID"].nunique()

# Count unique products using StockCode, not descriptions.
total_products = product_sales["StockCode"].nunique()

return_value = abs(returns["Revenue"].sum())

print(f"Product Sales Revenue: £{product_sales_revenue:,.2f}")
print(f"Total Units Sold: {total_units_sold:,}")
print(f"Total Invoices: {total_invoices:,}")
print(f"Total Customers: {total_customers:,}")
print(f"Unique Products: {total_products:,}")
print(f"Return Value: £{return_value:,.2f}")

# ==================================================
# REVENUE BY YEAR
# ==================================================

print("\nREVENUE BY YEAR")
print("=" * 60)

yearly_revenue = (
    sales.groupby("Year")["Revenue"]
    .sum()
    .sort_index()
)

print(yearly_revenue.map(lambda x: f"£{x:,.2f}").to_string())

yearly_revenue.to_csv(
    OUTPUT_DIR / "revenue_by_year.csv"
)

# ==================================================
# MONTHLY REVENUE
# ==================================================

print("\nMONTHLY REVENUE")
print("=" * 60)

monthly_revenue = (
    sales.groupby("InvoiceYearMonth")["Revenue"]
    .sum()
    .sort_index()
)

print(monthly_revenue.map(lambda x: f"£{x:,.2f}").to_string())

monthly_revenue.to_csv(
    OUTPUT_DIR / "monthly_revenue.csv"
)

# ==================================================
# REVENUE BY COUNTRY - TOP 10
# ==================================================

print("\nREVENUE BY COUNTRY - TOP 10")
print("=" * 60)

country_revenue = (
    sales.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print(country_revenue.map(lambda x: f"£{x:,.2f}").to_string())

country_revenue.to_csv(
    OUTPUT_DIR / "top_10_countries.csv"
)

# ==================================================
# TOP 10 PRODUCTS BY REVENUE
# ==================================================

print("\nTOP 10 PRODUCTS BY REVENUE")
print("=" * 60)

product_revenue = (
    product_sales.groupby("Description_Clean")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print(product_revenue.map(lambda x: f"£{x:,.2f}").to_string())

product_revenue.to_csv(
    OUTPUT_DIR / "top_10_products.csv"
)

# ==================================================
# CUSTOMER ANALYSIS
# ==================================================

print("\nCUSTOMER ANALYSIS")
print("=" * 60)

customer_analysis = (
    valid_transactions.groupby("Customer ID")
    .agg(
        Total_Invoices=("Invoice", "nunique"),
        Total_Revenue=("Revenue", "sum"),
        Total_Quantity=("Quantity", "sum")
    )
    .sort_values("Total_Revenue", ascending=False)
)

repeat_customers = (
    customer_analysis["Total_Invoices"] > 1
).sum()

one_time_customers = (
    customer_analysis["Total_Invoices"] == 1
).sum()

repeat_customer_rate = (
    repeat_customers / len(customer_analysis) * 100
)

print(f"Total Customers: {len(customer_analysis):,}")
print(f"Repeat Customers: {repeat_customers:,}")
print(f"One-Time Customers: {one_time_customers:,}")
print(f"Repeat Customer Rate: {repeat_customer_rate:.2f}%")

print("\nTOP 10 CUSTOMERS BY REVENUE")

top_customers = customer_analysis.head(10)

print(top_customers.to_string())

customer_analysis.to_csv(
    OUTPUT_DIR / "customer_analysis.csv"
)

top_customers.to_csv(
    OUTPUT_DIR / "top_10_customers.csv"
)

# ==================================================
# RETURNS ANALYSIS
# ==================================================

print("\nRETURNS ANALYSIS")
print("=" * 60)

total_return_lines = len(returns)

returned_quantity = returns["Quantity"].abs().sum()

return_value = abs(returns["Revenue"].sum())

return_rate = (
    return_value / product_sales_revenue * 100
    if product_sales_revenue != 0
    else 0
)

print(f"Return Transactions: {total_return_lines:,}")
print(f"Returned Quantity: {returned_quantity:,}")
print(f"Return Value: £{return_value:,.2f}")
print(f"Return Value Rate: {return_rate:.2f}%")

# Returns by year

returns_by_year = (
    returns.groupby("Year")["Revenue"]
    .sum()
    .abs()
    .sort_index()
)

print("\nRETURN VALUE BY YEAR")

print(
    returns_by_year
    .map(lambda x: f"£{x:,.2f}")
    .to_string()
)

returns_by_year.to_csv(
    OUTPUT_DIR / "returns_by_year.csv"
)

# ==================================================
# TOP 10 RETURNED PRODUCTS
# ==================================================

print("\nTOP 10 RETURNED PRODUCTS BY QUANTITY")
print("=" * 60)

# Exclude special stock codes and descriptions
# that do not represent identifiable products.

non_product_descriptions = [
    "UNKNOWN",
    "GIVEN AWAY",
    "PRINTING SMUDGES/THROWN AWAY",
    "UNSALEABLE, DESTROYED.",
    "EBAY SALES",
    "CHECK",
    "DAMAGED"
]

valid_returns = returns[
    (~returns["StockCode"].isin(special_codes)) &
    (returns["Description_Clean"].notna()) &
    (~returns["Description_Clean"].isin(non_product_descriptions))
].copy()

top_returned_products = (
    valid_returns.groupby("Description_Clean")["Quantity"]
    .apply(lambda x: x.abs().sum())
    .sort_values(ascending=False)
    .head(10)
)

print(top_returned_products.to_string())

top_returned_products.to_csv(
    OUTPUT_DIR / "top_10_returned_products.csv"
)

# ==================================================
# TRANSACTION TYPE ANALYSIS
# ==================================================

print("\nTRANSACTION TYPE ANALYSIS")
print("=" * 60)

transaction_analysis = (
    df.groupby("TransactionType")
    .agg(
        Transaction_Count=("Invoice", "count"),
        Total_Quantity=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum")
    )
    .sort_values("Transaction_Count", ascending=False)
)

print(transaction_analysis.to_string())

transaction_analysis.to_csv(
    OUTPUT_DIR / "transaction_type_analysis.csv"
)

# ==================================================
# DATA COVERAGE NOTES
# ==================================================

print("\nDATA COVERAGE")
print("=" * 60)

print("2009: Data starts in December.")
print("2011: Data ends on December 9.")
print("December 2011 is an incomplete month.")

# ==================================================
# FINAL SUMMARY
# ==================================================

print("\nANALYSIS COMPLETED")
print("=" * 60)

print(f"Database: {DB_PATH}")
print(f"Results saved in: {OUTPUT_DIR}")

print("\nGenerated Files:")

for file in sorted(OUTPUT_DIR.glob("*.csv")):
    print(f"- {file.name}")