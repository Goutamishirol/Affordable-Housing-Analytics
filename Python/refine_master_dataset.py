import pandas as pd
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

INPUT = BASE / "Dataset" / "processed" / "master_oecd_affordable_housing.csv"
OUTPUT = BASE / "Dataset" / "processed" / "master_oecd_affordable_housing_refined.csv"

df = pd.read_csv(INPUT, low_memory=False)

before = len(df)

# Keep only rows with actual numeric values
df = df[df["numeric_value"].notna()].copy()

# Trim spaces
for col in ["country_name", "indicator_name", "attribute"]:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

# Remove Excel helper columns
df = df[
    ~df["attribute"].str.contains(
        r"^Column\s+[A-Z]+$",
        case=False,
        na=False,
        regex=True,
    )
]

# Remove year-only attributes
df = df[
    ~df["attribute"].str.fullmatch(
        r"\d{4}",
        na=False
    )
]

# Remove obvious notes / metadata
bad_words = [
    "Not available",
    "comparability",
    "limitations",
    "Data refer",
    "Table",
    "Column",
    "Year |",
    "Year1",
    "Year2",
    "Original language",
]

pattern = "|".join(bad_words)

df = df[
    ~df["attribute"].str.contains(
        pattern,
        case=False,
        na=False,
        regex=True,
    )
]

after = len(df)
print(df[[
    "indicator_code",
    "country_name",
    "year",
    "attribute",
    "numeric_value"
]].head(30))
print("\n========== SAMPLE DATA ==========\n")

print(
    df[
        [
            "indicator_code",
            "country_name",
            "year",
            "attribute",
            "numeric_value",
        ]
    ].head(30)
)

df.to_csv(OUTPUT, index=False)

print("=" * 60)
print("REFINEMENT COMPLETE")
print("=" * 60)
print(f"Rows Before : {before:,}")
print(f"Rows After  : {after:,}")
print(f"Removed     : {before-after:,}")
print(f"Saved to    : {OUTPUT}")