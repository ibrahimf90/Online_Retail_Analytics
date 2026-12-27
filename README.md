Retail Sales & Customer Analytics
An end-to-end data analytics project using the UCI Online Retail II dataset. The project demonstrates data cleaning and preparation with Python, storage in SQLite, exploratory analysis, and business reporting in Power BI.
Project Objectives

- Clean and prepare retail transaction data from two Excel sheets.
- Build a reusable SQLite database.
- Analyze revenue, sales activity, products, customers, countries, and returns.
- Export a Power BI-ready dataset.
- Present business insights through an interactive Power BI report.
  Dataset
  Source: UCI Machine Learning Repository — Online Retail II

The source workbook contains two sheets:

- Year 2009-2010
- Year 2010-2011
  After combining the sheets, the dataset contains 1,067,371 rows and 8 original columns.

The original workbook is expected at:
dataset/online_retail.xlsx
Please download the dataset from the UCI source and place it in that location before running the project scripts.
Tools & Technologies

- Python — data preparation and analysis
- pandas / NumPy — data manipulation
- openpyxl — Excel workbook reading
- SQLite — database storage
- SQLAlchemy — database toolkit
- Matplotlib / Seaborn — data visualization libraries
- Power BI — interactive business intelligence report
- Jupyter Notebook — data inspection and preparation workflow
  Project Structure
  Online_Retail_Analytics/
  ├── dataset/
  │ └── online_retail.xlsx
  ├── notebooks/
  │ ├── 01_data_inspection.ipynb
  │ └── 02_power_bi_preparation.ipynb
  ├── scripts/
  │ ├── data_cleaning.py
  │ ├── data_analysis.py
  │ └── export_powerbi.py
  ├── output/
  │ ├── retail_analytics.db
  │ ├── PowerBI_Retail_Transactions.csv
  │ └── analysis_results/
  ├── requirements.txt
  └── README.md
  Generated files in output/ are created by the scripts and may be excluded from version control when they are large. The source Excel workbook and exported CSV should not be committed to GitHub if they exceed GitHub's file-size limits; provide download instructions instead.
  Setup

1. Clone the repository
   git clone https://github.com/ibrahimf90/Online_Retail_Analytics.git
   cd Online_Retail_Analytics
2. Create and activate a Conda environment
   conda create -n data-analytics python=3.13
   conda activate data-analytics
3. Install dependencies
   pip install -r requirements.txt
4. Add the source dataset
   Download the Online Retail II workbook from the UCI link above and save it as:
   dataset/online_retail.xlsx
   Run the Project
   Run the scripts from the project root directory, in this order.
5. Clean the data and create the database
   python scripts/data_cleaning.py
   This script combines the two source sheets, standardizes fields, converts data types, creates analysis features, classifies transaction types, and saves:

- output/retail_analytics.db
- output/PowerBI_Retail_Transactions.csv

2. Run the analysis
   python scripts/data_analysis.py
   The analysis script reads the SQLite database and generates analysis outputs in:
   output/analysis_results/
3. Export the Power BI dataset
   python scripts/export_powerbi.py
   This script exports the retail_transactions table from SQLite to:
   output/PowerBI_Retail_Transactions.csv
   Data Preparation Notes
   The cleaning workflow preserves records that may carry business meaning:

- Duplicate rows are retained rather than automatically removed.
- Negative quantities are retained and classified according to transaction type.
- Zero-price and negative-price records are retained.
- Special transaction codes are classified separately, including postage, manual adjustments, discounts, samples, and bad-debt adjustments.
- Revenue is calculated as Quantity × Price.
  The resulting dataset contains 16 columns, including derived fields such as Revenue, Description_Clean, Year, Month, MonthName, InvoiceYearMonth, IsReturn, and TransactionType.
  Key Dataset Checks
  The completed cleaning run produced:
  Check Result
  Total rows 1,067,371
  Total columns 16
  Duplicate rows retained 26,616
  Missing values after cleaning 0
  Product Sale rows 1,041,630
  Return rows 21,911
  Postage rows 2,122
  Manual Adjustment rows 1,421
  Discount rows 177
  Sample rows 104
  Bad Debt Adjustment rows 6
  Power BI Report
  The Power BI report contains the following pages:

1. Home
2. Business Overview
3. Products Analysis
4. Customers Analysis
5. Sales & Revenue
6. Returns Analysis
7. 2009 Summary
8. 2010 Summary
9. 2011 Summary
   To refresh the report, use output/PowerBI_Retail_Transactions.csv as the data source.
   Analysis Considerations

- December 2011 is incomplete; the source data ends on 9 December 2011. Avoid comparing it with complete months without accounting for the partial period.
- The 2009 data begins in December, so 2009 is not a full-year comparison period.
- The dataset does not contain cost-of-goods-sold information, so profit cannot be calculated reliably.
- Returns and special transaction types should be handled deliberately when interpreting sales and revenue metrics.
  Author
  Ibrahim Fayyad

Portfolio: ibrahimf90.netlify.app

GitHub: github.com/ibrahimf90
