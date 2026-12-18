
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent

CATALOG_FILE = (
    PROJECT_DIR / "reports" / "mfapi_scheme_catalog.csv"
)

REPORT_DIR = PROJECT_DIR / "reports"

# Read the downloaded catalogue
df = pd.read_csv(
    CATALOG_FILE,
    dtype={"schemeCode": "string"}
)

print("Total catalogue records:", len(df))

# Bluestock scheme details
targets = [
    ("HDFC Top 100", 125497, ["HDFC", "Top 100"]),
    ("SBI Bluechip", 119551, ["SBI", "Bluechip"]),
    ("ICICI Bluechip", 120503, ["ICICI Prudential", "Bluechip"]),
    ("Nippon Large Cap", 118632, ["Nippon India", "Large Cap"]),
    ("Axis Bluechip", 119092, ["Axis", "Bluechip"]),
    ("Kotak Bluechip", 120841, ["Kotak", "Bluechip"])
]

all_results = []

for fund, code, keywords in targets:

    print("\n" + "=" * 65)
    print("FUND:", fund)
    print("BLUESTOCK CODE:", code)
    print("=" * 65)

    # Check the exact Bluestock code
    exact = df[
        df["schemeCode"].str.strip() == str(code)
    ]

    print("\nExact code lookup:")

    if exact.empty:
        print("Code not found in downloaded catalogue.")
    else:
        print(exact[["schemeCode", "schemeName"]].to_string(index=False))

    # Search full catalogue using fund name keywords
    mask = pd.Series(True, index=df.index)

    for keyword in keywords:
        mask &= df["schemeName"].str.contains(
            keyword,
            case=False,
            na=False,
            regex=False
        )

    matches = df[mask][["schemeCode", "schemeName"]]

    print("\nPossible name matches:")

    if matches.empty:
        print("No matching records found.")
    else:
        print(matches.to_string(index=False))

        for _, row in matches.iterrows():
            all_results.append({
                "project_fund": fund,
                "bluestock_code": code,
                "candidate_code": row["schemeCode"],
                "candidate_name": row["schemeName"]
            })

# Save all candidate matches
if all_results:

    result = pd.DataFrame(all_results)

    output = REPORT_DIR / "verified_scheme_candidates.csv"

    result.to_csv(output, index=False)

    print("\nCandidate results saved:", output)

print("\nSCHEME CATALOGUE VERIFICATION COMPLETED")
