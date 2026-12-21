# Bluestock Mutual Fund Analytics

# Data Dictionary

## 1. Overview

This document describes the SQLite database structure, columns, data types, business definitions, keys and source datasets.

**Database tables:** 11
**Documented columns:** 86

## 2. Table and Column Definitions

### dim_date

Calendar dimension used for time-based analysis.

**Source dataset:** `Derived from dates in NAV, AUM, SIP, category inflow, folio count, transactions, portfolio and benchmark datasets.`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| date_key | INTEGER | No | Yes | ? | Integer calendar key in YYYYMMDD format. |
| full_date | TEXT | Yes | No | ? | Calendar date in YYYY-MM-DD format. |
| year | INTEGER | Yes | No | ? | Calendar year. |
| quarter | INTEGER | Yes | No | ? | Calendar quarter, from 1 to 4. |
| month | INTEGER | Yes | No | ? | Calendar month, from 1 to 12. |
| month_name | TEXT | Yes | No | ? | Name of the calendar month. |
| day | INTEGER | Yes | No | ? | Day of the calendar month. |

### dim_fund

Master details of mutual fund schemes.

**Source dataset:** `01_fund_master_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| fund_key | INTEGER | No | Yes | ? | Unique internal key identifying a fund. |
| amfi_code | TEXT | Yes | No | ? | AMFI identifier of the mutual fund scheme. |
| fund_house | TEXT | Yes | No | ? | Asset management company managing the fund. |
| scheme_name | TEXT | Yes | No | ? | Name of the mutual fund scheme. |
| category | TEXT | No | No | ? | Broad mutual fund category. |
| sub_category | TEXT | No | No | ? | Specific scheme sub-category. |
| plan | TEXT | No | No | ? | Investment plan type, such as Direct or Regular. |
| launch_date | TEXT | No | No | ? | Date on which the scheme was launched. |
| benchmark | TEXT | No | No | ? | Benchmark associated with the scheme. |
| expense_ratio_pct | REAL | No | No | ? | Annual expense ratio expressed as a percentage. |
| exit_load_pct | REAL | No | No | ? | Exit load percentage applicable to the scheme. |
| min_sip_amount | INTEGER | No | No | ? | Minimum investment amount for an SIP in INR. |
| min_lumpsum_amount | INTEGER | No | No | ? | Minimum lump-sum investment in INR. |
| fund_manager | TEXT | No | No | ? | Name of the scheme fund manager. |
| risk_category | TEXT | No | No | ? | Risk classification of the scheme. |
| sebi_category_code | TEXT | No | No | ? | SEBI category classification code. |

### fact_aum

Assets Under Management by fund house and date.

**Source dataset:** `03_aum_by_fund_house_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| date_key | INTEGER | Yes | Yes | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| fund_house | TEXT | Yes | Yes | ? | Asset management company managing the fund. |
| aum_lakh_crore | REAL | No | No | ? | Assets Under Management in lakh crore rupees. |
| aum_crore | INTEGER | No | No | ? | Assets Under Management expressed in crore rupees. |
| num_schemes | INTEGER | No | No | ? | Number of schemes managed by the fund house. |

### fact_benchmark_indices

Historical closing values of benchmark indices.

**Source dataset:** `10_benchmark_indices_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| date_key | INTEGER | Yes | Yes | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| index_name | TEXT | Yes | Yes | ? | Name of the benchmark market index. |
| close_value | REAL | No | No | ? | Closing value of the benchmark index. |

### fact_category_inflows

Monthly net inflows by mutual fund category.

**Source dataset:** `05_category_inflows_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| date_key | INTEGER | Yes | Yes | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| category | TEXT | Yes | Yes | ? | Broad mutual fund category. |
| net_inflow_crore | REAL | No | No | ? | Net category inflow in crore rupees. |

### fact_industry_folio_count

Industry-level mutual fund folio statistics.

**Source dataset:** `06_industry_folio_count_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| date_key | INTEGER | No | Yes | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| total_folios_crore | REAL | No | No | ? | Total industry folio count in crore. |
| equity_folios_crore | REAL | No | No | ? | Equity folio count in crore. |
| debt_folios_crore | REAL | No | No | ? | Debt folio count in crore. |
| hybrid_folios_crore | REAL | No | No | ? | Hybrid folio count in crore. |
| others_folios_crore | REAL | No | No | ? | Other-category folio count in crore. |

### fact_nav

Historical Net Asset Value observations.

**Source dataset:** `02_nav_history_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| fund_key | INTEGER | Yes | Yes | dim_fund.fund_key | Unique internal key identifying a fund. |
| date_key | INTEGER | Yes | Yes | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| nav | REAL | Yes | No | ? | Net Asset Value per unit of a scheme. |

### fact_performance

Returns and risk metrics for mutual fund schemes.

**Source dataset:** `07_scheme_performance_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| fund_key | INTEGER | No | Yes | dim_fund.fund_key | Unique internal key identifying a fund. |
| return_1yr_pct | REAL | No | No | ? | One-year scheme return in percentage. |
| return_3yr_pct | REAL | No | No | ? | Three-year scheme return in percentage. |
| return_5yr_pct | REAL | No | No | ? | Five-year scheme return in percentage. |
| benchmark_3yr_pct | REAL | No | No | ? | Three-year benchmark return in percentage. |
| alpha | REAL | No | No | ? | Alpha metric supplied in scheme performance data. |
| beta | REAL | No | No | ? | Beta metric supplied in scheme performance data. |
| sharpe_ratio | REAL | No | No | ? | Risk-adjusted return measured by Sharpe ratio. |
| sortino_ratio | REAL | No | No | ? | Downside-risk-adjusted return measured by Sortino ratio. |
| std_dev_ann_pct | REAL | No | No | ? | Annualised standard deviation in percentage. |
| max_drawdown_pct | REAL | No | No | ? | Maximum drawdown in percentage. |
| aum_crore | INTEGER | No | No | ? | Assets Under Management expressed in crore rupees. |
| expense_ratio_pct | REAL | No | No | ? | Annual expense ratio expressed as a percentage. |
| morningstar_rating | INTEGER | No | No | ? | Morningstar rating supplied in source data. |
| risk_grade | TEXT | No | No | ? | Risk grade supplied in scheme performance data. |

### fact_portfolio_holdings

Stocks and allocation weights held by schemes.

**Source dataset:** `09_portfolio_holdings_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| fund_key | INTEGER | Yes | Yes | dim_fund.fund_key | Unique internal key identifying a fund. |
| date_key | INTEGER | Yes | Yes | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| stock_symbol | TEXT | Yes | Yes | ? | Stock exchange trading symbol. |
| stock_name | TEXT | No | No | ? | Name of the stock held by the scheme. |
| sector | TEXT | No | No | ? | Sector to which the stock belongs. |
| weight_pct | REAL | No | No | ? | Portfolio allocation weight in percentage. |
| market_value_cr | REAL | No | No | ? | Market value of holding in crore rupees. |
| current_price_inr | REAL | No | No | ? | Current stock price in Indian rupees. |

### fact_sip_inflows

Monthly Systematic Investment Plan statistics.

**Source dataset:** `04_monthly_sip_inflows_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| date_key | INTEGER | No | Yes | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| sip_inflow_crore | INTEGER | No | No | ? | Monthly SIP inflow in crore rupees. |
| active_sip_accounts_crore | REAL | No | No | ? | Active SIP accounts in crore. |
| new_sip_accounts_lakh | REAL | No | No | ? | New SIP accounts in lakh. |
| sip_aum_lakh_crore | REAL | No | No | ? | SIP Assets Under Management in lakh crore. |
| yoy_growth_pct | REAL | No | No | ? | Year-on-year SIP growth percentage. |

### fact_transactions

Investor transaction records.

**Source dataset:** `08_investor_transactions_cleaned.csv`

| Column | Data type | Not null | Primary key | Foreign key | Business definition |
|---|---|---|---|---|---|
| transaction_key | INTEGER | No | Yes | ? | Unique internal transaction record key. |
| investor_id | TEXT | Yes | No | ? | Source investor identifier; sensitive field. |
| fund_key | INTEGER | Yes | No | dim_fund.fund_key | Unique internal key identifying a fund. |
| date_key | INTEGER | Yes | No | dim_date.date_key | Integer calendar key in YYYYMMDD format. |
| transaction_type | TEXT | No | No | ? | Type of investor transaction. |
| amount_inr | INTEGER | Yes | No | ? | Transaction amount in Indian rupees. |
| state | TEXT | No | No | ? | State associated with the transaction. |
| city | TEXT | No | No | ? | City associated with the transaction. |
| city_tier | TEXT | No | No | ? | Classification of the transaction city. |
| age_group | TEXT | No | No | ? | Age group classification of the investor. |
| gender | TEXT | No | No | ? | Gender field supplied in the source data. |
| annual_income_lakh | REAL | No | No | ? | Annual income in lakh rupees. |
| payment_mode | TEXT | No | No | ? | Mode used to make the transaction. |
| kyc_status | TEXT | No | No | ? | Know Your Customer verification status. |

## 3. Source References

All source references below point to the cleaned local datasets.

- **dim_fund:** `01_fund_master_cleaned.csv`
- **dim_date:** `Derived from dates in NAV, AUM, SIP, category inflow, folio count, transactions, portfolio and benchmark datasets.`
- **fact_nav:** `02_nav_history_cleaned.csv`
- **fact_aum:** `03_aum_by_fund_house_cleaned.csv`
- **fact_sip_inflows:** `04_monthly_sip_inflows_cleaned.csv`
- **fact_category_inflows:** `05_category_inflows_cleaned.csv`
- **fact_industry_folio_count:** `06_industry_folio_count_cleaned.csv`
- **fact_performance:** `07_scheme_performance_cleaned.csv`
- **fact_transactions:** `08_investor_transactions_cleaned.csv`
- **fact_portfolio_holdings:** `09_portfolio_holdings_cleaned.csv`
- **fact_benchmark_indices:** `10_benchmark_indices_cleaned.csv`

## 4. Database Notes

- The database uses a star-schema-inspired design.
- `dim_fund` and `dim_date` provide dimension information.
- Fact tables store NAV, transactions, performance, AUM and supporting analytical data.
- Primary and foreign key relationships are documented in the table definitions.
- Investor transaction data is sensitive and the SQLite database must remain private.
