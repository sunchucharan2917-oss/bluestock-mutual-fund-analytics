# Mutual Fund Analytics Platform
## Day 2 – Data Cleaning and Preparation Report

**Prepared by:** Sunchu Charan
**Date:** 18 December 2026

### 1. Introduction

Today, I worked on cleaning and preparing the 10 datasets provided for the Mutual Fund Analytics project. I used Python and Pandas to inspect the data, identify possible issues, prepare cleaned copies and verify the results.

I kept the original datasets unchanged and saved the cleaned files separately in the data/processed folder.

### 2. Work Completed

- Inspected all 10 original datasets.
- Checked missing values and duplicate records.
- Checked date formats and numerical values.
- Checked scheme codes against the Fund Master dataset wherever required.
- Standardised dates and text columns where needed.
- Converted identifier columns to text where appropriate.
- Created separate cleaned CSV files.
- Verified the cleaned files using Python.
- Generated a final data-cleaning audit report.

### 3. Dataset Cleaning Summary

| Dataset | Records | Cleaning and validation work |
|---|---:|---|
| Fund Master | 40 | Standardised AMFI codes, text columns and launch dates. |
| NAV History | 46,000 | Standardised scheme codes and dates, and checked NAV values. |
| AUM by Fund House | 90 | Standardised dates and fund-house names. Verified AUM unit conversion. |
| Monthly SIP Inflows | 48 | Standardised month format and checked YoY growth calculations. |
| Category Inflows | 144 | Standardised months and category names, and checked inflow values. |
| Industry Folio Count | 21 | Standardised months and checked folio totals. |
| Scheme Performance | 40 | Standardised AMFI codes and text columns. Checked scheme identity and performance values. |
| Investor Transactions | 32,778 | Standardised investor IDs, scheme codes, dates and numerical values. |
| Portfolio Holdings | 322 | Standardised scheme codes, text columns and portfolio dates. |
| Benchmark Indices | 8,050 | Standardised dates and index names, and checked closing values. |

### 4. Important Findings

**Monthly SIP Inflows**

- Found 12 missing values in the yoy_growth_pct column.
- These values belong to January–December 2022.
- Previous-year comparison data is not available in the supplied dataset.
- Verified all 36 available YoY growth values against calculated values.
- Kept the 12 missing values unchanged instead of filling them with zero or an average.

**AUM by Fund House**

- Checked the relationship between lakh crore and crore values.
- All 90 records passed the unit conversion check.

**Industry Folio Count**

- Checked whether category folios add up to total folios.
- All 21 records were within a 0.01 crore rounding difference.

**Scheme Performance**

- Verified all 40 scheme codes against Fund Master.
- No scheme name mismatches were found.
- Some unusually high Sharpe ratios were identified for further review. Their values were not changed.

**Investor Transactions**

- Checked all 32,778 transaction records.
- All 40 scheme codes matched Fund Master.
- No missing values, duplicates or invalid transaction amounts were found.
- Investor-level information was kept private and was not included in this report.

**Portfolio Holdings**

- Verified all 34 scheme portfolio groups.
- Portfolio weight totals were between 99.98% and 100.02%.

**Benchmark Indices**

- Checked 8,050 records across seven benchmark indices.
- No missing values, duplicate index-date combinations or invalid closing values were found.

### 5. Cleaned Files Created

The following cleaned files were saved in data/processed:

1. 01_fund_master_cleaned.csv
2. 02_nav_history_cleaned.csv
3. 03_aum_by_fund_house_cleaned.csv
4. 04_monthly_sip_inflows_cleaned.csv
5. 05_category_inflows_cleaned.csv
6. 06_industry_folio_count_cleaned.csv
7. 07_scheme_performance_cleaned.csv
8. 08_investor_transactions_cleaned.csv
9. 09_portfolio_holdings_cleaned.csv
10. 10_benchmark_indices_cleaned.csv

### 6. Final Data Quality Audit

- Total cleaned datasets: 10
- Total records across datasets: 87,533
- All 10 datasets passed the automated final audit.
- No duplicate rows were found.
- The 12 expected missing SIP growth values were preserved.

The final audit report was saved as:

reports/day2_final_cleaning_audit.csv

### 7. Tools Used

- Python 3.13.17
- Pandas
- PowerShell
- CSV files
- Git for project version control

### 8. Work Still Pending

- Complete SQL database design.
- Review the official Bluestock Day 2 submission requirements.
- Add the Day 2 documentation and required files to Git.
- Obtain approval for the candidate scheme-code changes identified during Day 1.

### 9. Conclusion

I completed the main data-cleaning activities for all 10 datasets. I created separate cleaned CSV files, preserved the original datasets and performed validation checks.

The final audit passed for all 10 cleaned files. The cleaned datasets are now available for the next stage of the project, including SQL database design and further analysis.
