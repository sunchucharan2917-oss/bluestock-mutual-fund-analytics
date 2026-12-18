
from pathlib import Path
import re
import time

import pandas as pd
import requests


# ============================================================
# BLUESTOCK - VERIFIED CANDIDATE NAV FETCH
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "mfapi_candidate_nav_pending_pm_approval"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# Candidate mappings verified against MFAPI metadata.
# Original Bluestock codes are preserved.
# Replacement codes are still pending PM approval.

SCHEMES = [
    {
        "name": "HDFC Top 100",
        "original_code": 125497,
        "candidate_code": 119018,
        "house": "HDFC Mutual Fund",
        "scheme_name": "HDFC Large Cap Fund",
        "plan": "Direct",
    },
    {
        "name": "SBI Bluechip",
        "original_code": 119551,
        "candidate_code": 103504,
        "house": "SBI Mutual Fund",
        "scheme_name": "SBI Large Cap Fund",
        "plan": "Regular",
    },
    {
        "name": "ICICI Bluechip",
        "original_code": 120503,
        "candidate_code": 108466,
        "house": "ICICI Prudential Mutual Fund",
        "scheme_name": "ICICI Prudential Large Cap Fund",
        "plan": "Regular",
    },
    {
        "name": "Nippon Large Cap",
        "original_code": 118632,
        "candidate_code": 106235,
        "house": "Nippon India Mutual Fund",
        "scheme_name": "Nippon India Large Cap Fund",
        "plan": "Regular",
    },
    {
        "name": "Axis Bluechip",
        "original_code": 119092,
        "candidate_code": 112277,
        "house": "Axis Mutual Fund",
        "scheme_name": "Axis Large Cap Fund",
        "plan": "Regular",
    },
    {
        "name": "Kotak Bluechip",
        "original_code": 120841,
        "candidate_code": 114458,
        "house": "Kotak Mahindra Mutual Fund",
        "scheme_name": "Kotak Large Cap Fund",
        "plan": "Regular",
    },
]


session = requests.Session()
session.headers.update({
    "User-Agent": "Bluestock-Mutual-Fund-Analytics/1.0"
})

results = []


def verify_metadata(meta, scheme):

    api_house = str(meta.get("fund_house", "")).strip()
    api_name = str(meta.get("scheme_name", "")).strip()
    api_category = str(meta.get("scheme_category", "")).strip()
    api_isin = str(meta.get("isin_growth", "")).strip()

    checks = {
        "house_match":
            api_house.casefold() == scheme["house"].casefold(),

        "name_match":
            scheme["scheme_name"].casefold() in api_name.casefold(),

        "plan_match":
            re.search(
                rf"\b{scheme['plan']}\s+Plan\b",
                api_name,
                flags=re.IGNORECASE
            ) is not None,

        "growth_match":
            re.search(
                r"\bGrowth(?:\s+Option)?\b",
                api_name,
                flags=re.IGNORECASE
            ) is not None,

        "category_match":
            "large cap" in api_category.casefold(),

        "isin_match":
            re.fullmatch(
                r"INF[A-Z0-9]{9}",
                api_isin,
                flags=re.IGNORECASE
            ) is not None,
    }

    return checks, api_house, api_name, api_category, api_isin


print("=" * 70)
print("BLUESTOCK - VERIFIED CANDIDATE NAV FETCH")
print("=" * 70)

for scheme in SCHEMES:

    code = scheme["candidate_code"]

    result = {
        "fund": scheme["name"],
        "original_code": scheme["original_code"],
        "candidate_code": code,
        "api_scheme_name": "",
        "isin": "",
        "records_received": 0,
        "valid_records_saved": 0,
        "invalid_records": 0,
        "invalid_dates": 0,
        "invalid_nav_values": 0,
        "duplicate_dates": 0,
        "metadata_passed": False,
        "status": "",
        "saved_file": "",
        "rejected_file": "",
    }

    print("\n" + "=" * 70)
    print("FUND:", scheme["name"])
    print("Original Bluestock code:", scheme["original_code"])
    print("Candidate MFAPI code:", code)
    print("=" * 70)

    try:

        # 1. Fetch historical NAV data.
        url = f"https://api.mfapi.in/mf/{code}"

        response = session.get(url, timeout=60)
        response.raise_for_status()

        payload = response.json()

        if not isinstance(payload, dict):
            raise ValueError("Unexpected API response format.")

        meta = payload.get("meta") or {}
        nav_records = payload.get("data") or []

        # 2. Verify the scheme identity.
        checks, api_house, api_name, api_category, api_isin = (
            verify_metadata(meta, scheme)
        )

        result["api_scheme_name"] = api_name
        result["isin"] = api_isin

        print("API fund house:", api_house)
        print("API scheme name:", api_name)

        print("\nMetadata checks:")
        for name, passed in checks.items():
            print(f"{name}: {passed}")

        if not all(checks.values()):
            result["status"] = "METADATA_VALIDATION_FAILED"
            print("\nREJECTED: Metadata does not match.")

            results.append(result)
            time.sleep(2)
            continue

        result["metadata_passed"] = True

        # 3. Check whether NAV records are available.
        if not nav_records:
            result["status"] = "NO_NAV_DATA"
            print("\nNo historical NAV records returned.")

            results.append(result)
            time.sleep(2)
            continue

        df = pd.DataFrame(nav_records)

        result["records_received"] = len(df)

        if not {"date", "nav"}.issubset(df.columns):
            raise ValueError("API response lacks date or nav columns.")

        # Preserve original API values for audit.
        df["date_original"] = df["date"].astype(str)
        df["nav_original"] = df["nav"].astype(str)

        # Convert values into suitable data types.
        df["date"] = pd.to_datetime(
            df["date"],
            dayfirst=True,
            errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"],
            errors="coerce"
        )

        # 4. Identify invalid records.
        invalid_date_mask = df["date"].isna()

        invalid_nav_mask = (
            df["nav"].isna() | (df["nav"] <= 0)
        )

        invalid_mask = invalid_date_mask | invalid_nav_mask

        invalid_rows = df.loc[invalid_mask].copy()
        valid_df = df.loc[~invalid_mask].copy()

        result["invalid_records"] = len(invalid_rows)
        result["invalid_dates"] = int(invalid_date_mask.sum())
        result["invalid_nav_values"] = int(invalid_nav_mask.sum())

        print("\nNAV quality checks:")
        print("Records received:", len(df))
        print("Invalid records:", len(invalid_rows))
        print("Invalid dates:", result["invalid_dates"])
        print("Invalid NAV values:", result["invalid_nav_values"])

        # 5. Save invalid records separately.
        if not invalid_rows.empty:

            invalid_rows["reason"] = "Invalid date or NAV value"

            rejected_file = (
                OUTPUT_DIR / f"{code}_rejected_records.csv"
            )

            invalid_rows.to_csv(rejected_file, index=False)

            result["rejected_file"] = str(rejected_file)

            print("Rejected records saved:", rejected_file.name)

        # 6. Check duplicate dates.
        duplicate_mask = valid_df["date"].duplicated(keep=False)

        duplicate_rows = valid_df.loc[duplicate_mask].copy()

        result["duplicate_dates"] = int(
            valid_df["date"].duplicated().sum()
        )

        print("Duplicate dates:", result["duplicate_dates"])

        if not duplicate_rows.empty:

            duplicate_file = (
                OUTPUT_DIR / f"{code}_duplicate_records.csv"
            )

            duplicate_rows.to_csv(duplicate_file, index=False)

            result["status"] = "DUPLICATE_DATE_REVIEW_REQUIRED"

            print("Duplicate records saved:", duplicate_file.name)
            print("Clean NAV file not saved.")

            results.append(result)
            time.sleep(2)
            continue

        if valid_df.empty:

            result["status"] = "NO_VALID_NAV_RECORDS"

            results.append(result)
            time.sleep(2)
            continue

        # 7. Prepare the valid NAV dataset.
        clean_df = valid_df.copy()

        clean_df["original_bluestock_code"] = (
            scheme["original_code"]
        )
        clean_df["candidate_mfapi_code"] = code
        clean_df["original_scheme_name"] = scheme["name"]
        clean_df["api_fund_house"] = api_house
        clean_df["api_scheme_name"] = api_name
        clean_df["isin_growth"] = api_isin

        clean_df = clean_df[
            [
                "original_bluestock_code",
                "candidate_mfapi_code",
                "original_scheme_name",
                "api_fund_house",
                "api_scheme_name",
                "isin_growth",
                "date",
                "nav",
            ]
        ]

        clean_df = clean_df.sort_values("date").reset_index(drop=True)

        # 8. Save valid NAV data separately.
        output_file = (
            OUTPUT_DIR / f"{code}_candidate_nav.csv"
        )

        clean_df.to_csv(output_file, index=False)

        result["valid_records_saved"] = len(clean_df)
        result["saved_file"] = str(output_file)

        if not invalid_rows.empty:
            result["status"] = (
                "SAVED_WITH_INVALID_RECORDS_QUARANTINED"
                "_PENDING_PM_APPROVAL"
            )
        else:
            result["status"] = "SAVED_PENDING_PM_APPROVAL"

        print("\nValid NAV records saved:", len(clean_df))
        print("Candidate file:", output_file.name)
        print("Final status:", result["status"])

    except (
        requests.RequestException,
        ValueError,
        KeyError
    ) as error:

        result["status"] = f"FAILED: {error}"

        print("\nFETCH FAILED:", error)

    results.append(result)
    time.sleep(2)


# 9. Save the final summary report.
summary = pd.DataFrame(results)

summary_file = (
    REPORT_DIR / "verified_candidate_nav_summary.csv"
)

summary.to_csv(summary_file, index=False)

print("\n" + "=" * 70)
print("FINAL NAV VALIDATION SUMMARY")
print("=" * 70)

print(
    summary[
        [
            "fund",
            "candidate_code",
            "records_received",
            "valid_records_saved",
            "invalid_records",
            "status",
        ]
    ].to_string(index=False)
)

print("\nSummary report saved:", summary_file)
print("Candidate NAV folder:", OUTPUT_DIR)
print("\nPROCESS COMPLETED")
