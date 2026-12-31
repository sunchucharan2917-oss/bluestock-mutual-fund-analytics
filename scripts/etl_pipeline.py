from pathlib import Path
import logging
import subprocess
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
LOADER = SCRIPTS_DIR / "load_data_to_sqlite.py"

REQUIRED_FILES = [
    "01_fund_master_cleaned.csv",
    "02_nav_history_cleaned.csv",
    "03_aum_by_fund_house_cleaned.csv",
    "04_monthly_sip_inflows_cleaned.csv",
    "05_category_inflows_cleaned.csv",
    "06_industry_folio_count_cleaned.csv",
    "07_scheme_performance_cleaned.csv",
    "08_investor_transactions_cleaned.csv",
    "09_portfolio_holdings_cleaned.csv",
    "10_benchmark_indices_cleaned.csv",
]

LOG_DIR = BASE_DIR / "reports"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "etl_pipeline.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

def main():
    try:
        logging.info("ETL pipeline started.")

        missing = [
            name for name in REQUIRED_FILES
            if not (DATA_DIR / name).is_file()
        ]

        if missing:
            raise FileNotFoundError(
                f"Missing processed datasets: {missing}"
            )

        if not LOADER.is_file():
            raise FileNotFoundError(
                f"Loader script not found: {LOADER}"
            )

        print("Starting Bluestock ETL pipeline...")

        subprocess.run(
            [sys.executable, str(LOADER)],
            cwd=BASE_DIR,
            check=True
        )

        if not DB_PATH.is_file() or DB_PATH.stat().st_size == 0:
            raise RuntimeError("SQLite database missing or empty.")

        logging.info("ETL pipeline completed successfully.")
        print("ETL PIPELINE COMPLETED SUCCESSFULLY.")

        return 0

    except Exception:
        logging.exception("ETL pipeline failed.")
        print("ETL PIPELINE FAILED. Check reports/etl_pipeline.log.")
        return 1


if __name__ == "__main__":
    sys.exit(main())