
import requests
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

# Search names and corresponding Bluestock codes
schemes = [
    ("HDFC Top 100", 125497),
    ("SBI Bluechip", 119551),
    ("ICICI Prudential Bluechip", 120503),
    ("Nippon India Large Cap", 118632),
    ("Axis Bluechip", 119092),
    ("Kotak Bluechip", 120841),
]

BASE_URL = "https://api.mfapi.in/mf/search"

results = []

for name, project_code in schemes:

    print("\n" + "=" * 60)
    print("Searching:", name)
    print("Bluestock code:", project_code)

    try:
        response = requests.get(
            BASE_URL,
            params={"q": name},
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        # Handle the normal list response
        if isinstance(data, dict):
            data = data.get("data", [])

        if not isinstance(data, list):
            print("Unexpected API response format.")
            continue

        if not data:
            print("No matching schemes found.")
            continue

        for item in data[:15]:

            code = item.get("schemeCode")
            scheme_name = item.get("schemeName")

            results.append({
                "search_name": name,
                "bluestock_code": project_code,
                "api_scheme_code": code,
                "api_scheme_name": scheme_name
            })

            print("API code:", code)
            print("API name:", scheme_name)
            print("-" * 40)

    except (requests.RequestException, ValueError) as error:
        print("Search error:", error)

# Save search results
if results:
    result_df = pd.DataFrame(results)

    output_file = REPORT_DIR / "scheme_code_verification.csv"
    result_df.to_csv(output_file, index=False)

    print("\nSearch results saved:", output_file)

print("\nSCHEME CODE SEARCH COMPLETED")
