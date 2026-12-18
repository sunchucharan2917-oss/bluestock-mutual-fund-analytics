

from pathlib import Path
import time
import requests
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

# Save progress after every successful batch
CHECKPOINT = REPORT_DIR / "mfapi_scheme_catalog_checkpoint.csv"
FINAL_FILE = REPORT_DIR / "mfapi_scheme_catalog.csv"

URL = "https://api.mfapi.in/mf"
PAGE_SIZE = 1000
DELAY_SECONDS = 15

session = requests.Session()
session.headers.update({
    "User-Agent": "MutualFundAnalytics/1.0"
})

# Resume from previously saved records
if CHECKPOINT.exists():
    existing = pd.read_csv(CHECKPOINT)
    offset = len(existing)
    print("Resuming from saved records:", offset)
else:
    offset = 0
    print("Starting new catalogue download.")

while True:

    print(f"\nRequesting records from offset {offset}")

    response = None

    # Limited retry for HTTP 429
    for attempt in range(1, 4):

        try:
            response = session.get(
                URL,
                params={"limit": PAGE_SIZE, "offset": offset},
                timeout=60
            )

            if response.status_code == 429:

                retry_header = response.headers.get("Retry-After")

                if retry_header and retry_header.isdigit():
                    wait = max(60, int(retry_header))
                else:
                    wait = 60 * attempt

                print(
                    f"Rate limit reached. "
                    f"Waiting {wait} seconds. Attempt {attempt}/3"
                )

                if attempt == 3:
                    raise RuntimeError(
                        "Rate limit continues. Stopping safely."
                    )

                time.sleep(wait)
                continue

            response.raise_for_status()
            break

        except requests.RequestException as error:
            print("Request failed:", error)
            raise

    if response is None:
        break

    page = response.json()

    if isinstance(page, dict):
        page = page.get("data", [])

    if not isinstance(page, list):
        raise ValueError("Unexpected API response format.")

    if not page:
        print("No more records available.")
        break

    page_df = pd.DataFrame(page)

    # Save every successful page immediately
    write_header = not CHECKPOINT.exists()

    page_df.to_csv(
        CHECKPOINT,
        mode="a",
        header=write_header,
        index=False
    )

    offset += len(page_df)

    print("Records saved in this batch:", len(page_df))
    print("Total records saved:", offset)

    if len(page_df) < PAGE_SIZE:
        print("Last page reached.")
        break

    # Be gentle with the public API
    print(f"Waiting {DELAY_SECONDS} seconds...")
    time.sleep(DELAY_SECONDS)

# Create final catalogue from saved checkpoint
if CHECKPOINT.exists():

    catalogue = pd.read_csv(CHECKPOINT)

    catalogue = catalogue.drop_duplicates(
        subset=["schemeCode"]
    )

    catalogue.to_csv(FINAL_FILE, index=False)

    print("\nUnique schemes saved:", len(catalogue))
    print("Final catalogue:", FINAL_FILE)

print("\nCATALOGUE DOWNLOAD FINISHED")
