
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

# Read the fund master dataset
df = pd.read_csv(DATA_DIR / "01_fund_master.csv")

# Columns required by Bluestock
columns = [
    "fund_house",
    "category",
    "sub_category",
    "risk_category"
]

results = []

print("=" * 60)
print("FUND MASTER EXPLORATION")
print("=" * 60)

for column in columns:

    print(f"\n{column.upper()}")
    print("-" * 40)

    counts = df[column].value_counts(dropna=False)

    print("Unique values:", df[column].nunique(dropna=True))

    for value, count in counts.items():

        print(f"{value}: {count} schemes")

        results.append({
            "column": column,
            "value": value,
            "scheme_count": count
        })

# Save the exploration results
result_df = pd.DataFrame(results)

output_file = REPORT_DIR / "fund_master_exploration.csv"

result_df.to_csv(output_file, index=False)

print("\nExploration completed!")
print("Report saved:", output_file)
