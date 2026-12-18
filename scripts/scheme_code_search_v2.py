
import requests
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

# Short search terms and relevant scheme keywords
searches = {
    "HDFC": ["top 100"],
    "SBI": ["bluechip", "large cap"],
    "ICICI": ["bluechip", "large cap"],
    "Nippon": ["large cap"],
    "Axis": ["bluechip", "large cap"],
    "Kotak": ["bluechip", "large cap"]
}

BASE_URL = "https://api.mfapi.in/mf/search"
all_results = []

for search_term, keywords in searches.items():

    print("\n" + "=" * 65)
    print("SEARCH:", search_term)
    print("=" * 65)

    try:
        response = requests.get(
            BASE_URL,
            params={"q": search_term},
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        # Handle possible response formats
        if isinstance(data, dict):
            data = data.get("data", [])

        if not isinstance(data, list):
            print("Unexpected API response:", data)
            continue

        print("Total API results:", len(data))

        # Filter matching scheme names
        matches = [
            item for item in data
            if any(
                keyword in item.get("schemeName", "").lower()
                for keyword in keywords
            )
        ]

        if not matches:
            print("No matching scheme names found.")
            continue

        for item in matches:

            code = item.get("schemeCode")
            name = item.get("schemeName")

            print(f"Code: {code}")
            print(f"Name: {name}")
            print("-" * 50)

            all_results.append({
                "search_term": search_term,
                "scheme_code": code,
                "scheme_name": name
            })

    except requests.RequestException as error:
        print("API request error:", error)

# Save results
if all_results:

    result_df = pd.DataFrame(all_results)

    output_file = REPORT_DIR / "scheme_code_search_v2.csv"

    result_df.to_csv(output_file, index=False)

    print("\nResults saved:", output_file)

else:
    print("\nNo scheme matches were collected.")

print("\nSCHEME SEARCH COMPLETED")
