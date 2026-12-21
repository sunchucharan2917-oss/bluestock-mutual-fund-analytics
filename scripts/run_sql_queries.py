
from pathlib import Path
import sqlite3

import pandas as pd
from sqlalchemy import create_engine


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

SQL_FILE = BASE_DIR / "sql" / "analytics_queries.sql"
DB_FILE = BASE_DIR / "data" / "db" / "bluestock_mf.db"

OUTPUT_DIR = BASE_DIR / "reports" / "sql_query_results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# CHECK REQUIRED FILES
# --------------------------------------------------

if not SQL_FILE.exists():
    raise FileNotFoundError(f"SQL file not found: {SQL_FILE}")

if not DB_FILE.exists():
    raise FileNotFoundError(f"Database not found: {DB_FILE}")


# --------------------------------------------------
# READ SQL QUERIES
# --------------------------------------------------

sql_text = SQL_FILE.read_text(encoding="utf-8")

statements = []
buffer = ""

for line in sql_text.splitlines(keepends=True):
    buffer += line

    if sqlite3.complete_statement(buffer):
        statement = buffer.strip()
        buffer = ""

        # Ignore comments and empty statements.
        meaningful_lines = [
            item.strip()
            for item in statement.splitlines()
            if item.strip() and not item.strip().startswith("--")
        ]

        if meaningful_lines:
            statements.append(statement)

if buffer.strip():
    raise ValueError("SQL file contains an incomplete SQL statement.")

if len(statements) != 10:
    raise ValueError(
        f"Expected 10 SQL queries, but found {len(statements)}."
    )


# --------------------------------------------------
# CONNECT TO SQLITE
# --------------------------------------------------

engine = create_engine(f"sqlite:///{DB_FILE.as_posix()}")

print("\n" + "=" * 65)
print("BLUESTOCK - SQL ANALYTICAL QUERY EXECUTION")
print("=" * 65)


# --------------------------------------------------
# EXECUTE AND EXPORT EACH QUERY
# --------------------------------------------------

summary = []
all_passed = True

try:

    with engine.connect() as connection:

        for number, statement in enumerate(statements, start=1):

            output_file = OUTPUT_DIR / f"Q{number:02d}_results.csv"

            try:

                result = pd.read_sql_query(
                    statement,
                    connection
                )

                result.to_csv(
                    output_file,
                    index=False
                )

                print(f"\nQ{number:02d}: PASS")
                print(f"Rows returned: {len(result):,}")
                print(f"Columns: {', '.join(result.columns)}")
                print("Preview:")

                print(
                    result.head(5).to_string(index=False)
                    if not result.empty
                    else "No rows returned."
                )

                summary.append({
                    "query_number": f"Q{number:02d}",
                    "status": "PASS",
                    "rows_returned": len(result),
                    "output_file": output_file.name
                })

            except Exception as error:

                all_passed = False

                print(f"\nQ{number:02d}: FAIL")
                print("Error:", error)

                summary.append({
                    "query_number": f"Q{number:02d}",
                    "status": "FAIL",
                    "rows_returned": 0,
                    "output_file": ""
                })

finally:
    engine.dispose()


# --------------------------------------------------
# SAVE EXECUTION SUMMARY
# --------------------------------------------------

summary_df = pd.DataFrame(summary)

summary_file = OUTPUT_DIR / "query_execution_summary.csv"

summary_df.to_csv(
    summary_file,
    index=False
)

print("\n" + "=" * 65)
print("SQL QUERY EXECUTION SUMMARY")
print("=" * 65)

print(summary_df.to_string(index=False))

passed = (summary_df["status"] == "PASS").sum()

print(f"\nQueries passed: {passed}/10")
print(f"Results folder: {OUTPUT_DIR}")

if all_passed and passed == 10:
    print("\nSUCCESS: ALL 10 SQL QUERIES EXECUTED.")
else:
    raise RuntimeError(
        "Some SQL queries failed. Review the errors before proceeding."
    )
