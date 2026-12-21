
from pathlib import Path
import sqlite3
import csv

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
OUTPUT = BASE_DIR / "reports" / "data_dictionary.csv"

TABLE_DESCRIPTIONS = {
    "dim_fund": "Master details of mutual fund schemes.",
    "dim_date": "Calendar dimension used for time-based analysis.",
    "fact_nav": "Historical Net Asset Value observations.",
    "fact_transactions": "Investor transaction records.",
    "fact_performance": "Returns and risk metrics for mutual fund schemes.",
    "fact_aum": "Assets Under Management by fund house and date.",
    "fact_sip_inflows": "Monthly Systematic Investment Plan statistics.",
    "fact_category_inflows": "Monthly net inflows by mutual fund category.",
    "fact_industry_folio_count": "Industry-level mutual fund folio statistics.",
    "fact_portfolio_holdings": "Stocks and allocation weights held by schemes.",
    "fact_benchmark_indices": "Historical closing values of benchmark indices."
}

COLUMN_DESCRIPTIONS = {
    "fund_key": "Unique internal key identifying a fund.",
    "amfi_code": "AMFI identifier of the mutual fund scheme.",
    "fund_house": "Asset management company managing the fund.",
    "scheme_name": "Name of the mutual fund scheme.",
    "category": "Broad mutual fund category.",
    "sub_category": "Specific scheme sub-category.",
    "plan": "Investment plan type, such as Direct or Regular.",
    "launch_date": "Date on which the scheme was launched.",
    "benchmark": "Benchmark associated with the scheme.",
    "expense_ratio_pct": "Annual expense ratio expressed as a percentage.",
    "exit_load_pct": "Exit load percentage applicable to the scheme.",
    "min_sip_amount": "Minimum investment amount for an SIP in INR.",
    "min_lumpsum_amount": "Minimum lump-sum investment in INR.",
    "fund_manager": "Name of the scheme fund manager.",
    "risk_category": "Risk classification of the scheme.",
    "sebi_category_code": "SEBI category classification code.",

    "date_key": "Integer calendar key in YYYYMMDD format.",
    "full_date": "Calendar date in YYYY-MM-DD format.",
    "year": "Calendar year.",
    "quarter": "Calendar quarter, from 1 to 4.",
    "month": "Calendar month, from 1 to 12.",
    "month_name": "Name of the calendar month.",
    "day": "Day of the calendar month.",

    "nav": "Net Asset Value per unit of a scheme.",
    "transaction_key": "Unique internal transaction record key.",
    "investor_id": "Source investor identifier; sensitive field.",
    "transaction_type": "Type of investor transaction.",
    "amount_inr": "Transaction amount in Indian rupees.",
    "state": "State associated with the transaction.",
    "city": "City associated with the transaction.",
    "city_tier": "Classification of the transaction city.",
    "age_group": "Age group classification of the investor.",
    "gender": "Gender field supplied in the source data.",
    "annual_income_lakh": "Annual income in lakh rupees.",
    "payment_mode": "Mode used to make the transaction.",
    "kyc_status": "Know Your Customer verification status.",

    "return_1yr_pct": "One-year scheme return in percentage.",
    "return_3yr_pct": "Three-year scheme return in percentage.",
    "return_5yr_pct": "Five-year scheme return in percentage.",
    "benchmark_3yr_pct": "Three-year benchmark return in percentage.",
    "alpha": "Alpha metric supplied in scheme performance data.",
    "beta": "Beta metric supplied in scheme performance data.",
    "sharpe_ratio": "Risk-adjusted return measured by Sharpe ratio.",
    "sortino_ratio": "Downside-risk-adjusted return measured by Sortino ratio.",
    "std_dev_ann_pct": "Annualised standard deviation in percentage.",
    "max_drawdown_pct": "Maximum drawdown in percentage.",
    "aum_crore": "Assets Under Management expressed in crore rupees.",
    "morningstar_rating": "Morningstar rating supplied in source data.",
    "risk_grade": "Risk grade supplied in scheme performance data.",

    "aum_lakh_crore": "Assets Under Management in lakh crore rupees.",
    "num_schemes": "Number of schemes managed by the fund house.",

    "sip_inflow_crore": "Monthly SIP inflow in crore rupees.",
    "active_sip_accounts_crore": "Active SIP accounts in crore.",
    "new_sip_accounts_lakh": "New SIP accounts in lakh.",
    "sip_aum_lakh_crore": "SIP Assets Under Management in lakh crore.",
    "yoy_growth_pct": "Year-on-year SIP growth percentage.",

    "net_inflow_crore": "Net category inflow in crore rupees.",
    "total_folios_crore": "Total industry folio count in crore.",
    "equity_folios_crore": "Equity folio count in crore.",
    "debt_folios_crore": "Debt folio count in crore.",
    "hybrid_folios_crore": "Hybrid folio count in crore.",
    "others_folios_crore": "Other-category folio count in crore.",

    "stock_symbol": "Stock exchange trading symbol.",
    "stock_name": "Name of the stock held by the scheme.",
    "sector": "Sector to which the stock belongs.",
    "weight_pct": "Portfolio allocation weight in percentage.",
    "market_value_cr": "Market value of holding in crore rupees.",
    "current_price_inr": "Current stock price in Indian rupees.",
    "portfolio_date": "Date of the portfolio holding report.",

    "index_name": "Name of the benchmark market index.",
    "close_value": "Closing value of the benchmark index."
}


def main():

    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    try:
        table_names = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        rows = []

        for (table_name,) in table_names:

            table_description = TABLE_DESCRIPTIONS.get(
                table_name,
                "Database table."
            )

            columns = connection.execute(
                f'PRAGMA table_info("{table_name}")'
            ).fetchall()

            foreign_keys = connection.execute(
                f'PRAGMA foreign_key_list("{table_name}")'
            ).fetchall()

            fk_map = {
                fk[3]: f"{fk[2]}.{fk[4]}"
                for fk in foreign_keys
            }

            for column in columns:

                column_name = column[1]
                data_type = column[2]
                not_null = column[3]
                primary_key = column[5]

                rows.append({
                    "table_name": table_name,
                    "table_description": table_description,
                    "column_name": column_name,
                    "data_type": data_type,
                    "not_null": "Yes" if not_null else "No",
                    "primary_key": "Yes" if primary_key else "No",
                    "foreign_key_reference": fk_map.get(
                        column_name, ""
                    ),
                    "description": COLUMN_DESCRIPTIONS.get(
                        column_name,
                        "Refer to the source dataset definition."
                    )
                })

        fieldnames = [
            "table_name",
            "table_description",
            "column_name",
            "data_type",
            "not_null",
            "primary_key",
            "foreign_key_reference",
            "description"
        ]

        with OUTPUT.open(
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(rows)

        print("\nDATA DICTIONARY CREATED SUCCESSFULLY")
        print("Database tables:", len(table_names))
        print("Documented columns:", len(rows))
        print("Output:", OUTPUT)

        print("\nTable summary:")

        for table_name, in table_names:
            count = sum(
                row["table_name"] == table_name
                for row in rows
            )
            print(f"{table_name}: {count} columns")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
