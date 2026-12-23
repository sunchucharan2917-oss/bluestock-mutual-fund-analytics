from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR / "data" / "processed" /
    "07_scheme_performance_cleaned.csv"
)

# Map user risk appetite to dataset risk grades
RISK_MAPPING = {
    "low": ["Low"],
    "moderate": ["Moderate", "Moderately High"],
    "high": ["High", "Very High"]
}


def recommend_funds(risk_appetite, performance_data):

    appetite = str(risk_appetite).strip().lower()

    if appetite not in RISK_MAPPING:
        raise ValueError(
            "Choose Low, Moderate or High risk."
        )

    required_columns = [
        "amfi_code",
        "scheme_name",
        "fund_house",
        "risk_grade",
        "sharpe_ratio",
        "aum_crore"
    ]

    missing = [
        col for col in required_columns
        if col not in performance_data.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    data = performance_data.copy()

    data["risk_grade"] = (
        data["risk_grade"].astype("string").str.strip()
    )

    data["sharpe_ratio"] = pd.to_numeric(
        data["sharpe_ratio"], errors="coerce"
    )

    allowed_grades = RISK_MAPPING[appetite]

    matched = data[
        data["risk_grade"].isin(allowed_grades)
    ].dropna(subset=["sharpe_ratio"])

    matched = matched.drop_duplicates(
        subset=["amfi_code"]
    )

    recommendations = (
        matched.sort_values(
            "sharpe_ratio",
            ascending=False
        )
        .head(3)
        .reset_index(drop=True)
    )

    if recommendations.empty:
        print("No matching funds available.")
        return recommendations

    recommendations.insert(
        0,
        "Rank",
        range(1, len(recommendations) + 1)
    )

    print("\nMUTUAL FUND RECOMMENDATIONS")
    print("---------------------------")
    print("Risk appetite:", appetite.title())
    print("Matching grades:", allowed_grades)

    print(
        recommendations[
            [
                "Rank",
                "scheme_name",
                "fund_house",
                "risk_grade",
                "sharpe_ratio",
                "aum_crore"
            ]
        ].to_string(
            index=False,
            float_format=lambda x: f"{x:.3f}"
        )
    )

    return recommendations


def main():

    performance = pd.read_csv(DATA_PATH)

    print("ADVANCED MUTUAL FUND RECOMMENDER")

    risk = input(
        "Enter risk appetite (Low / Moderate / High): "
    )

    try:
        recommend_funds(risk, performance)
    except ValueError as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
