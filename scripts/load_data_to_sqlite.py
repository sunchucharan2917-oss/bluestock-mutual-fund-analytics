
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, event, text


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. READ CLEANED DATASETS
# --------------------------------------------------

print("\nREADING CLEANED DATASETS")

files = {
    "fund": "01_fund_master_cleaned.csv",
    "nav": "02_nav_history_cleaned.csv",
    "aum": "03_aum_by_fund_house_cleaned.csv",
    "sip": "04_monthly_sip_inflows_cleaned.csv",
    "category": "05_category_inflows_cleaned.csv",
    "folio": "06_industry_folio_count_cleaned.csv",
    "performance": "07_scheme_performance_cleaned.csv",
    "transactions": "08_investor_transactions_cleaned.csv",
    "portfolio": "09_portfolio_holdings_cleaned.csv",
    "benchmark": "10_benchmark_indices_cleaned.csv",
}

data = {}

for key, filename in files.items():
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")

    data[key] = pd.read_csv(path)
    print(f"{filename}: {len(data[key]):,} records")


# --------------------------------------------------
# 3. DATE CONVERSION HELPERS
# --------------------------------------------------

def parse_dates(series, monthly=False):
    values = series.astype("string").str.strip()

    if monthly:
        values = values + "-01"

    result = pd.to_datetime(
        values,
        format="%Y-%m-%d",
        errors="raise"
    )

    return result.dt.strftime("%Y-%m-%d")


# Collect every date used by the datasets.
date_specs = [
    ("nav", "date", False),
    ("aum", "date", False),
    ("sip", "month", True),
    ("category", "month", True),
    ("folio", "month", True),
    ("transactions", "transaction_date", False),
    ("portfolio", "portfolio_date", False),
    ("benchmark", "date", False),
]

all_dates = set()

for key, column, monthly in date_specs:
    parsed = parse_dates(data[key][column], monthly)

    all_dates.update(parsed.tolist())


# --------------------------------------------------
# 4. CREATE DATE DIMENSION
# --------------------------------------------------

sorted_dates = sorted(all_dates)

dim_date = pd.DataFrame({
    "full_date": sorted_dates
})

date_values = pd.to_datetime(dim_date["full_date"])

dim_date["date_key"] = date_values.dt.strftime(
    "%Y%m%d"
).astype("int64")

dim_date["year"] = date_values.dt.year
dim_date["quarter"] = date_values.dt.quarter
dim_date["month"] = date_values.dt.month
dim_date["month_name"] = date_values.dt.month_name()
dim_date["day"] = date_values.dt.day

dim_date = dim_date[
    [
        "date_key",
        "full_date",
        "year",
        "quarter",
        "month",
        "month_name",
        "day",
    ]
]

date_map = dict(
    zip(dim_date["full_date"], dim_date["date_key"])
)


def attach_date_key(frame, source_column, monthly=False):
    result = frame.copy()

    parsed = parse_dates(
        result[source_column],
        monthly=monthly
    )

    result["date_key"] = parsed.map(date_map)

    if result["date_key"].isna().any():
        raise ValueError(
            f"Date mapping failed for {source_column}"
        )

    result["date_key"] = result["date_key"].astype("int64")

    result = result.drop(columns=[source_column])

    return result


# --------------------------------------------------
# 5. CREATE FUND DIMENSION
# --------------------------------------------------

dim_fund = data["fund"].copy()

dim_fund["amfi_code"] = (
    dim_fund["amfi_code"].astype(str).str.strip()
)

if dim_fund["amfi_code"].duplicated().any():
    raise ValueError("Duplicate AMFI codes in Fund Master")

dim_fund.insert(
    0,
    "fund_key",
    range(1, len(dim_fund) + 1)
)

fund_map = dict(
    zip(dim_fund["amfi_code"], dim_fund["fund_key"])
)


def attach_fund_key(frame):
    result = frame.copy()

    result["amfi_code"] = (
        result["amfi_code"].astype(str).str.strip()
    )

    result["fund_key"] = result["amfi_code"].map(fund_map)

    if result["fund_key"].isna().any():
        unknown = (
            result.loc[result["fund_key"].isna(), "amfi_code"]
            .unique()
            .tolist()
        )

        raise ValueError(f"Unknown AMFI codes: {unknown[:10]}")

    result["fund_key"] = result["fund_key"].astype("int64")

    return result.drop(columns=["amfi_code"])


# --------------------------------------------------
# 6. PREPARE NAV FACT
# --------------------------------------------------

fact_nav = attach_fund_key(data["nav"])
fact_nav = attach_date_key(fact_nav, "date")

fact_nav = fact_nav[
    ["fund_key", "date_key", "nav"]
]


# --------------------------------------------------
# 7. PREPARE TRANSACTION FACT
# --------------------------------------------------

fact_transactions = attach_fund_key(data["transactions"])

fact_transactions = attach_date_key(
    fact_transactions,
    "transaction_date"
)

fact_transactions = fact_transactions[
    [
        "investor_id",
        "fund_key",
        "date_key",
        "transaction_type",
        "amount_inr",
        "state",
        "city",
        "city_tier",
        "age_group",
        "gender",
        "annual_income_lakh",
        "payment_mode",
        "kyc_status",
    ]
]


# --------------------------------------------------
# 8. PREPARE PERFORMANCE FACT
# --------------------------------------------------

fact_performance = attach_fund_key(data["performance"])

fact_performance = fact_performance[
    [
        "fund_key",
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating",
        "risk_grade",
    ]
]


# --------------------------------------------------
# 9. PREPARE AUM FACT
# --------------------------------------------------

fact_aum = attach_date_key(data["aum"], "date")

fact_aum = fact_aum[
    [
        "date_key",
        "fund_house",
        "aum_lakh_crore",
        "aum_crore",
        "num_schemes",
    ]
]


# --------------------------------------------------
# 10. PREPARE SIP FACT
# --------------------------------------------------

fact_sip = attach_date_key(
    data["sip"],
    "month",
    monthly=True
)

fact_sip = fact_sip[
    [
        "date_key",
        "sip_inflow_crore",
        "active_sip_accounts_crore",
        "new_sip_accounts_lakh",
        "sip_aum_lakh_crore",
        "yoy_growth_pct",
    ]
]


# --------------------------------------------------
# 11. PREPARE CATEGORY INFLOW FACT
# --------------------------------------------------

fact_category = attach_date_key(
    data["category"],
    "month",
    monthly=True
)

fact_category = fact_category[
    ["date_key", "category", "net_inflow_crore"]
]


# --------------------------------------------------
# 12. PREPARE INDUSTRY FOLIO FACT
# --------------------------------------------------

fact_folio = attach_date_key(
    data["folio"],
    "month",
    monthly=True
)

fact_folio = fact_folio[
    [
        "date_key",
        "total_folios_crore",
        "equity_folios_crore",
        "debt_folios_crore",
        "hybrid_folios_crore",
        "others_folios_crore",
    ]
]


# --------------------------------------------------
# 13. PREPARE PORTFOLIO HOLDINGS FACT
# --------------------------------------------------

fact_portfolio = attach_fund_key(data["portfolio"])

fact_portfolio = attach_date_key(
    fact_portfolio,
    "portfolio_date"
)

fact_portfolio = fact_portfolio[
    [
        "fund_key",
        "date_key",
        "stock_symbol",
        "stock_name",
        "sector",
        "weight_pct",
        "market_value_cr",
        "current_price_inr",
    ]
]


# --------------------------------------------------
# 14. PREPARE BENCHMARK FACT
# --------------------------------------------------

fact_benchmark = attach_date_key(
    data["benchmark"],
    "date"
)

fact_benchmark = fact_benchmark[
    ["date_key", "index_name", "close_value"]
]


# --------------------------------------------------
# 15. PREPARE TABLE LOAD ORDER
# --------------------------------------------------

tables = [
    ("dim_fund", dim_fund),
    ("dim_date", dim_date),
    ("fact_nav", fact_nav),
    ("fact_transactions", fact_transactions),
    ("fact_performance", fact_performance),
    ("fact_aum", fact_aum),
    ("fact_sip_inflows", fact_sip),
    ("fact_category_inflows", fact_category),
    ("fact_industry_folio_count", fact_folio),
    ("fact_portfolio_holdings", fact_portfolio),
    ("fact_benchmark_indices", fact_benchmark),
]


# --------------------------------------------------
# 16. SQLALCHEMY CONNECTION
# --------------------------------------------------

engine = create_engine(
    f"sqlite:///{DB_PATH.as_posix()}"
)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()


# --------------------------------------------------
# 17. LOAD DATA INTO SQLITE
# --------------------------------------------------

print("\nLOADING DATA INTO SQLITE")

delete_order = [
    "fact_transactions",
    "fact_nav",
    "fact_performance",
    "fact_aum",
    "fact_sip_inflows",
    "fact_category_inflows",
    "fact_industry_folio_count",
    "fact_portfolio_holdings",
    "fact_benchmark_indices",
    "dim_date",
    "dim_fund",
]

with engine.begin() as connection:

    # Clear old data so the script can be safely rerun.
    for table in delete_order:
        connection.execute(text(f"DELETE FROM {table}"))

    # Insert dimensions first, followed by fact tables.
    for table, frame in tables:
        frame.to_sql(
            name=table,
            con=connection,
            if_exists="append",
            index=False,
            chunksize=500,
            method="multi",
        )

        print(f"Loaded {table}: {len(frame):,} records")


# --------------------------------------------------
# 18. VERIFY DATABASE COUNTS
# --------------------------------------------------

print("\nDATABASE ROW COUNT VERIFICATION")

expected = {
    "dim_fund": len(data["fund"]),
    "fact_nav": len(data["nav"]),
    "fact_aum": len(data["aum"]),
    "fact_sip_inflows": len(data["sip"]),
    "fact_category_inflows": len(data["category"]),
    "fact_industry_folio_count": len(data["folio"]),
    "fact_performance": len(data["performance"]),
    "fact_transactions": len(data["transactions"]),
    "fact_portfolio_holdings": len(data["portfolio"]),
    "fact_benchmark_indices": len(data["benchmark"]),
}

all_passed = True

with engine.connect() as connection:

    for table, expected_count in expected.items():

        actual_count = connection.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar_one()

        status = "PASS" if actual_count == expected_count else "FAIL"

        print(
            f"{table:32s} "
            f"Expected: {expected_count:7,} "
            f"Actual: {actual_count:7,} "
            f"{status}"
        )

        if actual_count != expected_count:
            all_passed = False

    fk_errors = connection.exec_driver_sql(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("\nForeign key errors:", len(fk_errors))

    if fk_errors:
        all_passed = False

if not all_passed:
    raise RuntimeError(
        "Database validation failed. Please investigate before proceeding."
    )

print("\nSUCCESS: ALL DATASETS LOADED AND VERIFIED.")

engine.dispose()

from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, event, text


# ==========================================================
# BLUESTOCK MUTUAL FUND ANALYTICS
# Load 10 cleaned CSV datasets into SQLite
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 1. READ ALL CLEANED DATASETS
# ==========================================================

print("\n" + "=" * 65)
print("BLUESTOCK - SQLITE DATA LOADING")
print("=" * 65)

FILES = {
    "fund": "01_fund_master_cleaned.csv",
    "nav": "02_nav_history_cleaned.csv",
    "aum": "03_aum_by_fund_house_cleaned.csv",
    "sip": "04_monthly_sip_inflows_cleaned.csv",
    "category": "05_category_inflows_cleaned.csv",
    "folio": "06_industry_folio_count_cleaned.csv",
    "performance": "07_scheme_performance_cleaned.csv",
    "transactions": "08_investor_transactions_cleaned.csv",
    "portfolio": "09_portfolio_holdings_cleaned.csv",
    "benchmark": "10_benchmark_indices_cleaned.csv",
}

AMFI_DATASETS = {
    "fund",
    "nav",
    "performance",
    "transactions",
    "portfolio",
}

data = {}

for key, filename in FILES.items():

    filepath = DATA_DIR / filename

    if not filepath.exists():
        raise FileNotFoundError(f"Dataset not found: {filepath}")

    if key in AMFI_DATASETS:
        df = pd.read_csv(filepath, dtype={"amfi_code": "string"})
        df["amfi_code"] = df["amfi_code"].str.strip()
    else:
        df = pd.read_csv(filepath)

    data[key] = df

    print(f"{filename}: {len(df):,} rows")


# ==========================================================
# 2. DATE STANDARDISATION
# ==========================================================

def convert_date(series, monthly=False):

    values = series.astype("string").str.strip()

    if monthly:
        values = values + "-01"

    dates = pd.to_datetime(
        values,
        format="%Y-%m-%d",
        errors="raise"
    )

    return dates.dt.strftime("%Y-%m-%d")


# Collect all dates from the datasets.

date_columns = [
    ("nav", "date", False),
    ("aum", "date", False),
    ("sip", "month", True),
    ("category", "month", True),
    ("folio", "month", True),
    ("transactions", "transaction_date", False),
    ("portfolio", "portfolio_date", False),
    ("benchmark", "date", False),
]

all_dates = set()

for dataset, column, monthly in date_columns:

    dates = convert_date(
        data[dataset][column],
        monthly=monthly
    )

    all_dates.update(dates.tolist())

sorted_dates = sorted(all_dates)


# ==========================================================
# 3. CREATE DATE DIMENSION
# ==========================================================

dim_date = pd.DataFrame({
    "full_date": sorted_dates
})

date_series = pd.to_datetime(dim_date["full_date"])

dim_date["date_key"] = (
    date_series.dt.strftime("%Y%m%d").astype("int64")
)

dim_date["year"] = date_series.dt.year
dim_date["quarter"] = date_series.dt.quarter
dim_date["month"] = date_series.dt.month
dim_date["month_name"] = date_series.dt.month_name()
dim_date["day"] = date_series.dt.day

dim_date = dim_date[
    [
        "date_key",
        "full_date",
        "year",
        "quarter",
        "month",
        "month_name",
        "day"
    ]
]

date_map = dict(
    zip(dim_date["full_date"], dim_date["date_key"])
)


def add_date_key(df, source_column, monthly=False):

    result = df.copy()

    dates = convert_date(
        result[source_column],
        monthly=monthly
    )

    result["date_key"] = dates.map(date_map)

    if result["date_key"].isna().any():
        raise ValueError(
            f"Unmatched dates found in {source_column}"
        )

    result["date_key"] = result["date_key"].astype("int64")

    result.drop(columns=[source_column], inplace=True)

    return result


# ==========================================================
# 4. CREATE FUND DIMENSION
# ==========================================================

dim_fund = data["fund"].copy()

dim_fund["amfi_code"] = (
    dim_fund["amfi_code"].astype("string").str.strip()
)

if dim_fund["amfi_code"].isna().any():
    raise ValueError("Missing AMFI codes in Fund Master")

if dim_fund["amfi_code"].duplicated().any():
    raise ValueError("Duplicate AMFI codes in Fund Master")

dim_fund.insert(
    0,
    "fund_key",
    range(1, len(dim_fund) + 1)
)

fund_map = dict(
    zip(dim_fund["amfi_code"], dim_fund["fund_key"])
)


def add_fund_key(df):

    result = df.copy()

    result["amfi_code"] = (
        result["amfi_code"].astype("string").str.strip()
    )

    result["fund_key"] = result["amfi_code"].map(fund_map)

    if result["fund_key"].isna().any():

        unknown = (
            result.loc[
                result["fund_key"].isna(),
                "amfi_code"
            ].unique().tolist()
        )

        raise ValueError(
            f"AMFI codes missing from Fund Master: {unknown[:10]}"
        )

    result["fund_key"] = result["fund_key"].astype("int64")

    result.drop(columns=["amfi_code"], inplace=True)

    return result


# ==========================================================
# 5. PREPARE NAV FACT
# ==========================================================

fact_nav = add_fund_key(data["nav"])

fact_nav = add_date_key(
    fact_nav,
    "date"
)

fact_nav = fact_nav[
    ["fund_key", "date_key", "nav"]
]


# ==========================================================
# 6. PREPARE TRANSACTION FACT
# ==========================================================

fact_transactions = add_fund_key(
    data["transactions"]
)

fact_transactions = add_date_key(
    fact_transactions,
    "transaction_date"
)

fact_transactions = fact_transactions[
    [
        "investor_id",
        "fund_key",
        "date_key",
        "transaction_type",
        "amount_inr",
        "state",
        "city",
        "city_tier",
        "age_group",
        "gender",
        "annual_income_lakh",
        "payment_mode",
        "kyc_status"
    ]
]


# ==========================================================
# 7. PREPARE PERFORMANCE FACT
# ==========================================================

fact_performance = add_fund_key(
    data["performance"]
)

fact_performance = fact_performance[
    [
        "fund_key",
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating",
        "risk_grade"
    ]
]


# ==========================================================
# 8. PREPARE AUM FACT
# ==========================================================

fact_aum = add_date_key(
    data["aum"],
    "date"
)

fact_aum = fact_aum[
    [
        "date_key",
        "fund_house",
        "aum_lakh_crore",
        "aum_crore",
        "num_schemes"
    ]
]


# ==========================================================
# 9. PREPARE SIP INFLOW FACT
# ==========================================================

fact_sip = add_date_key(
    data["sip"],
    "month",
    monthly=True
)

fact_sip = fact_sip[
    [
        "date_key",
        "sip_inflow_crore",
        "active_sip_accounts_crore",
        "new_sip_accounts_lakh",
        "sip_aum_lakh_crore",
        "yoy_growth_pct"
    ]
]


# ==========================================================
# 10. PREPARE CATEGORY INFLOW FACT
# ==========================================================

fact_category = add_date_key(
    data["category"],
    "month",
    monthly=True
)

fact_category = fact_category[
    [
        "date_key",
        "category",
        "net_inflow_crore"
    ]
]


# ==========================================================
# 11. PREPARE INDUSTRY FOLIO FACT
# ==========================================================

fact_folio = add_date_key(
    data["folio"],
    "month",
    monthly=True
)

fact_folio = fact_folio[
    [
        "date_key",
        "total_folios_crore",
        "equity_folios_crore",
        "debt_folios_crore",
        "hybrid_folios_crore",
        "others_folios_crore"
    ]
]


# ==========================================================
# 12. PREPARE PORTFOLIO HOLDINGS FACT
# ==========================================================

fact_portfolio = add_fund_key(
    data["portfolio"]
)

fact_portfolio = add_date_key(
    fact_portfolio,
    "portfolio_date"
)

fact_portfolio = fact_portfolio[
    [
        "fund_key",
        "date_key",
        "stock_symbol",
        "stock_name",
        "sector",
        "weight_pct",
        "market_value_cr",
        "current_price_inr"
    ]
]


# ==========================================================
# 13. PREPARE BENCHMARK FACT
# ==========================================================

fact_benchmark = add_date_key(
    data["benchmark"],
    "date"
)

fact_benchmark = fact_benchmark[
    [
        "date_key",
        "index_name",
        "close_value"
    ]
]


# ==========================================================
# 14. BUILD TABLE LOADING LIST
# ==========================================================

table_data = [
    ("dim_fund", dim_fund),
    ("dim_date", dim_date),
    ("fact_nav", fact_nav),
    ("fact_transactions", fact_transactions),
    ("fact_performance", fact_performance),
    ("fact_aum", fact_aum),
    ("fact_sip_inflows", fact_sip),
    ("fact_category_inflows", fact_category),
    ("fact_industry_folio_count", fact_folio),
    ("fact_portfolio_holdings", fact_portfolio),
    ("fact_benchmark_indices", fact_benchmark),
]


# ==========================================================
# 15. PRE-LOAD DUPLICATE CHECKS
# ==========================================================

duplicate_checks = [
    ("fact_nav", fact_nav, ["fund_key", "date_key"]),
    ("fact_performance", fact_performance, ["fund_key"]),
    ("fact_aum", fact_aum, ["date_key", "fund_house"]),
    ("fact_sip_inflows", fact_sip, ["date_key"]),
    ("fact_category_inflows", fact_category, ["date_key", "category"]),
    ("fact_industry_folio_count", fact_folio, ["date_key"]),
    (
        "fact_portfolio_holdings",
        fact_portfolio,
        ["fund_key", "date_key", "stock_symbol"]
    ),
    (
        "fact_benchmark_indices",
        fact_benchmark,
        ["date_key", "index_name"]
    ),
]

for table_name, frame, key_columns in duplicate_checks:

    if frame.duplicated(subset=key_columns).any():
        raise ValueError(
            f"Duplicate business keys found in {table_name}: "
            f"{key_columns}"
        )


# ==========================================================
# 16. CONNECT TO SQLITE
# ==========================================================

engine = create_engine(
    f"sqlite:///{DB_PATH.as_posix()}"
)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):

    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()


# ==========================================================
# 17. LOAD ALL TABLES IN ONE TRANSACTION
# ==========================================================

print("\n" + "=" * 65)
print("LOADING DATA INTO SQLITE")
print("=" * 65)

delete_order = [
    "fact_transactions",
    "fact_nav",
    "fact_performance",
    "fact_aum",
    "fact_sip_inflows",
    "fact_category_inflows",
    "fact_industry_folio_count",
    "fact_portfolio_holdings",
    "fact_benchmark_indices",
    "dim_date",
    "dim_fund"
]

try:

    with engine.begin() as connection:

        # Remove previously loaded data.
        # The transaction will roll back if loading fails.

        for table in delete_order:
            connection.execute(
                text(f"DELETE FROM {table}")
            )

        # Insert dimension and fact tables.

        for table, frame in table_data:

            frame.to_sql(
                name=table,
                con=connection,
                if_exists="append",
                index=False,
                chunksize=500
            )

            print(
                f"Loaded {table:32s}: "
                f"{len(frame):,} rows"
            )

        # Foreign key validation.

        fk_errors = connection.exec_driver_sql(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if fk_errors:
            raise RuntimeError(
                f"Foreign key validation failed: {fk_errors[:10]}"
            )

except Exception:

    engine.dispose()
    raise


# ==========================================================
# 18. VERIFY ROW COUNTS
# ==========================================================

expected_counts = {
    "dim_fund": len(data["fund"]),
    "fact_nav": len(data["nav"]),
    "fact_aum": len(data["aum"]),
    "fact_sip_inflows": len(data["sip"]),
    "fact_category_inflows": len(data["category"]),
    "fact_industry_folio_count": len(data["folio"]),
    "fact_performance": len(data["performance"]),
    "fact_transactions": len(data["transactions"]),
    "fact_portfolio_holdings": len(data["portfolio"]),
    "fact_benchmark_indices": len(data["benchmark"])
}

print("\n" + "=" * 65)
print("DATABASE ROW COUNT VERIFICATION")
print("=" * 65)

all_passed = True

with engine.connect() as connection:

    for table, expected in expected_counts.items():

        actual = connection.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar_one()

        status = "PASS" if actual == expected else "FAIL"

        print(
            f"{table:32s} "
            f"Expected: {expected:7,} "
            f"Actual: {actual:7,} "
            f"{status}"
        )

        if actual != expected:
            all_passed = False

    # Verify the date dimension.

    date_count = connection.execute(
        text("SELECT COUNT(*) FROM dim_date")
    ).scalar_one()

    print(f"\ndim_date records: {date_count:,}")

    # Final foreign key validation.

    fk_errors = connection.exec_driver_sql(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("Foreign key errors:", len(fk_errors))

    if fk_errors:
        all_passed = False


engine.dispose()


# ==========================================================
# 19. FINAL RESULT
# ==========================================================

print("\n" + "=" * 65)

if all_passed:

    total_source_rows = sum(expected_counts.values())

    print("SUCCESS: ALL 10 DATASETS LOADED AND VERIFIED")
    print(f"Total source records loaded: {total_source_rows:,}")
    print(f"SQLite database: {DB_PATH}")

else:

    raise RuntimeError(
        "Database row-count verification failed."
    )

print("=" * 65)
