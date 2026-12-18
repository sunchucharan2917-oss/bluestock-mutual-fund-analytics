
from pathlib import Path
import re
import time

import pandas as pd
import requests

# Main project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Folder to store downloaded NAV data
OUTPUT_DIR = PROJECT_DIR / "data" / "raw" / "live_nav"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Report folder
REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Six schemes specified in the Bluestock task
schemes = [
    {"code": 125497, "name": "HDFC Top 100 Direct"},
    {"code": 119551, "name": "SBI Bluechip"},
    {"code": 120503, "name": "ICICI Bluechip"},
    {"code": 118632, "name": "Nippon Large Cap"},
    {"code": 119092, "name": "Axis Bluechip"},
    {"code": 120841, "name": "Kotak Bluechip"},
]

session = requests.Session()
session.headers.update({
    "User-Agent": "MutualFundAnalytics/1.0"
})

results = []

print("=" * 60)
print("BLUESTOCK - LIVE NAV DATA FETCH")
print("=" * 60)

for scheme in schemes:

    code = scheme["code"]
    requested_name = scheme["name"]

    url = f"https://api.mfapi.in/mf/{code}"

    print(f"\nFetching: {requested_name}")
    print(f"Scheme code: {code}")

    try:
        response = session.get(url, timeout=30)
        response.raise_for_status()

        payload = response.json()

        metadata = payload.get("meta") or {}
        nav_records = payload.get("data") or []

        if not nav_records:
            print("No NAV records returned.")

            results.append({
                "scheme_code": code,
                "requested_name": requested_name,
                "api_scheme_name": metadata.get("scheme_name"),
                "records": 0,
                "status": "NO DATA"
            })
            continue

        # Convert JSON records into a DataFrame
        df = pd.DataFrame(nav_records)

        # Validate required API fields
        if not {"date", "nav"}.issubset(df.columns):
            raise ValueError("API response is missing date or nav.")

        # Convert date and NAV into suitable data types
        df["date"] = pd.to_datetime(
            df["date"],
            dayfirst=True,
            errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"],
            errors="coerce"
        )

        # Add scheme information
        df["scheme_code"] = code
        df["requested_scheme_name"] = requested_name
        df["api_scheme_name"] = metadata.get(
            "scheme_name", "Not provided"
        )

        # Arrange columns
        df = df[
            [
                "scheme_code",
                "requested_scheme_name",
                "api_scheme_name",
                "date",
                "nav"
            ]
        ]

        # Sort by date
        df = df.sort_values("date").reset_index(drop=True)

        # Save one CSV per scheme
        output_file = OUTPUT_DIR / f"{code}_nav_history.csv"

        df.to_csv(output_file, index=False)

        print("API scheme name:", metadata.get("scheme_name"))
        print("NAV records:", len(df))
        print("Saved file:", output_file.name)

        results.append({
            "scheme_code": code,
            "requested_name": requested_name,
            "api_scheme_name": metadata.get("scheme_name"),
            "records": len(df),
            "status": "SUCCESS"
        })

    except (requests.RequestException, ValueError) as error:

        print("Fetch failed:", error)

        results.append({
            "scheme_code": code,
            "requested_name": requested_name,
            "api_scheme_name": None,
            "records": 0,
            "status": f"FAILED: {error}"
        })

    # Small pause between requests
    time.sleep(1)

# Save fetch summary
summary = pd.DataFrame(results)

summary_file = REPORT_DIR / "live_nav_fetch_summary.csv"
summary.to_csv(summary_file, index=False)

print("\n" + "=" * 60)
print("LIVE NAV FETCH SUMMARY")
print("=" * 60)

print(summary.to_string(index=False))

print("\nSummary saved:", summary_file)
print("NAV CSV files saved in:", OUTPUT_DIR)
print("\nNAV FETCH PROCESS COMPLETED")
