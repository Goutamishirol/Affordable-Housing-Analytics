import pandas as pd
import re

INPUT_FILE = "Dataset/processed/master_oecd_affordable_housing.csv"
OUTPUT_FILE = "Dataset/processed/master_oecd_affordable_housing_clean.csv"

print("Loading master dataset...")
df = pd.read_csv(INPUT_FILE, low_memory=False)

print(f"Rows before cleaning: {len(df):,}")

# ----------------------------
# Clean Attribute
# ----------------------------

df["attribute"] = df["attribute"].fillna("").astype(str).str.strip()

# Normalize spaces
df["attribute"] = df["attribute"].str.replace(r"\s+", " ", regex=True)

# Standardize capitalization
replacements = {
    "Bottom Quintile": "Bottom quintile",
    "Top Quintile": "Top quintile",
    "2nd Quintile": "2nd quintile",
    "3rd Quintile": "3rd quintile",
    "4th Quintile": "4th quintile",
    "Rent (subsidised)": "Rent (subsidized)",
}

df["attribute"] = df["attribute"].replace(replacements)

# ----------------------------
# Remove obvious parser artifacts
# ----------------------------

bad_patterns = [
    r"^Year\b",
    r"^Year\s*\d+",
    r"^Year of",
    r"FranceOthers",
    r"HungaryOthers",
    r"FranceFlat",
    r"HungaryFlat",
    r"FranceSemi",
    r"HungarySemi",
]

mask = pd.Series(False, index=df.index)

for pattern in bad_patterns:
    mask |= df["attribute"].str.contains(pattern, case=False, regex=True)

# Remove extremely long descriptions
mask |= df["attribute"].str.len() > 80

removed = df[mask].copy()

df_clean = df[~mask].copy()

# ----------------------------
# Remove duplicates
# ----------------------------

df_clean = df_clean.drop_duplicates()

print(f"Rows after cleaning : {len(df_clean):,}")
print(f"Rows removed        : {len(removed):,}")

# ----------------------------
# Save outputs
# ----------------------------

df_clean.to_csv(OUTPUT_FILE, index=False)
removed.to_csv(
    "Dataset/processed/removed_parser_artifacts.csv",
    index=False
)

print("\nFiles created:")
print("✓ master_oecd_affordable_housing_clean.csv")
print("✓ removed_parser_artifacts.csv")
print("\nAnalytics dataset is ready.")