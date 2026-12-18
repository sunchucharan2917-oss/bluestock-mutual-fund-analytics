from pathlib import Path
import pandas as pd

# Locate the main project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Dataset and report folders
RAW_DATA_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

# Create reports folder if it does not exist
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# All 10 Bluestock datasets
files = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv"
]

summary = []

print("=" * 65)
print("BLUESTOCK - DATA QUALITY SUMMARY")
print("=" * 65)

# Inspect each dataset
for file_name in files:

    file_path = RAW_DATA_DIR / file_name

    if not file_path.exists():
        print(f"\nMISSING FILE: {file_name}")
        continue

    df = pd.read_csv(file_path, low_memory=False)

    missing = df.isnull().sum()
    duplicate_count = int(df.duplicated().sum())

    columns_with_missing = [
        column
        for column, count in missing.items()
        if count > 0
    ]

    summary.append({
        "dataset": file_name,
        "rows": len(df),
        "columns": len(df.columns),
        "missing_cells": int(missing.sum()),
        "duplicate_rows": duplicate_count,
        "columns_with_missing": ", ".join(
            columns_with_missing
        ) if columns_with_missing else "None"
    })

    print(f"\nDataset: {file_name}")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Missing cells: {int(missing.sum())}")
    print(f"Duplicate rows: {duplicate_count}")

    if columns_with_missing:
        print("Columns containing missing values:",
              columns_with_missing)
    else:
        print("No missing values detected.")

# Save the dataset quality summary
summary_df = pd.DataFrame(summary)

summary_csv = REPORT_DIR / "data_quality_summary.csv"
summary_df.to_csv(summary_csv, index=False)

# Validate AMFI scheme codes
print("\n" + "=" * 65)
print("AMFI SCHEME CODE VALIDATION")
print("=" * 65)

fund_file = RAW_DATA_DIR / "01_fund_master.csv"
nav_file = RAW_DATA_DIR / "02_nav_history.csv"

fund_master = pd.read_csv(fund_file)
nav_history = pd.read_csv(nav_file)

# Convert codes to a common numeric format
fund_codes = set(
    pd.to_numeric(
        fund_master["amfi_code"], errors="coerce"
    ).dropna().astype("int64")
)

nav_codes = set(
    pd.to_numeric(
        nav_history["amfi_code"], errors="coerce"
    ).dropna().astype("int64")
)

missing_codes = sorted(fund_codes - nav_codes)

print("Unique Fund Master codes:", len(fund_codes))
print("Unique NAV History codes:", len(nav_codes))
print("Fund Master codes missing in NAV History:",
      len(missing_codes))

if missing_codes:
    print("Codes requiring investigation:", missing_codes)
else:
    print("All Fund Master codes exist in NAV History.")

# Save a short text report
report_file = REPORT_DIR / "data_quality_summary.txt"

with open(report_file, "w", encoding="utf-8") as report:

    report.write("BLUESTOCK MUTUAL FUND - DATA QUALITY REPORT\n")
    report.write("=" * 55 + "\n\n")

    report.write("DATASET SUMMARY\n")
    report.write(summary_df.to_string(index=False))
    report.write("\n\nAMFI CODE VALIDATION\n")
    report.write(f"Fund Master unique codes: {len(fund_codes)}\n")
    report.write(f"NAV History unique codes: {len(nav_codes)}\n")
    report.write(
        f"Codes missing from NAV History: {len(missing_codes)}\n"
    )

    if missing_codes:
        report.write(f"Codes requiring investigation: {missing_codes}\n")
    else:
        report.write("All Fund Master codes exist in NAV History.\n")

print("\n" + "=" * 65)
print("DATA QUALITY INSPECTION COMPLETED")
print("CSV report saved:", summary_csv)
print("Text report saved:", report_file)
print("=" * 65)
