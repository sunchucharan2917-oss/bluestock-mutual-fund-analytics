
from pathlib import Path
import pandas as pd

# Project folder
PROJECT_DIR = Path(r"C:\Mutual_Fund_Analytics")

# Raw data folder
RAW_DATA_DIR = PROJECT_DIR / "data" / "raw"

# Check all CSV datasets
csv_files = list(RAW_DATA_DIR.glob("*.csv"))

print("MUTUAL FUND ANALYTICS - DATA INGESTION")
print("-" * 45)

print(f"Total CSV files found: {len(csv_files)}")

for file in csv_files:
    print(f"\nDataset: {file.name}")

    df = pd.read_csv(file)

    print("Shape:", df.shape)
    print("\nData Types:")
    print(df.dtypes)
    print("\nFirst 5 Rows:")
    print(df.head())

print("\nData ingestion inspection completed!")
