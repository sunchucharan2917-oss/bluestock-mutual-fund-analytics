
import pandas as pd
import requests

print("=" * 65)
print("AXIS LARGE CAP - SURROUNDING NAV RECORDS")
print("=" * 65)

url = "https://api.mfapi.in/mf/112277"

try:
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    payload = response.json()
    df = pd.DataFrame(payload.get("data", []))

    df["date"] = pd.to_datetime(
        df["date"],
        dayfirst=True,
        errors="coerce"
    )

    df["nav"] = pd.to_numeric(
        df["nav"],
        errors="coerce"
    )

    df = df.sort_values("date").reset_index(drop=True)

    # Locate the zero NAV record.
    invalid_rows = df[
        df["nav"].isna() | (df["nav"] <= 0)
    ]

    print("\nInvalid records:")
    print(invalid_rows.to_string(index=False))

    for index in invalid_rows.index:

        start = max(0, index - 3)
        end = min(len(df), index + 4)

        print("\n" + "-" * 65)
        print("NAV RECORDS AROUND THE INVALID VALUE")
        print("-" * 65)

        surrounding = df.iloc[start:end].copy()
        surrounding["date"] = surrounding["date"].dt.strftime(
            "%d-%m-%Y"
        )

        print(surrounding.to_string(index=False))

    print("\nInvestigation completed.")

except requests.RequestException as error:
    print("\nAPI request failed:", error)

except (ValueError, KeyError) as error:
    print("\nData inspection failed:", error)
