import pandas as pd

INPUT = "Dataset/processed/master_oecd_affordable_housing_clean.csv"
OUTPUT = "Dataset/processed/master_oecd_affordable_housing_sql.csv"

df = pd.read_csv(INPUT, low_memory=False)

# Boolean → 0/1
for col in ["is_percent_metric", "country_was_forward_filled"]:
    df[col] = (
        df[col]
        .fillna(False)
        .astype(str)
        .str.lower()
        .map({"true": 1, "false": 0})
        .fillna(0)
        .astype(int)
    )

# Convert numeric columns safely
for col in ["year", "numeric_value", "standardized_value", "source_row"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Empty strings instead of NaN for SQL import
df = df.where(pd.notnull(df), "")

df.to_csv(OUTPUT, index=False)

print("SQL dataset created successfully.")
bad = df[pd.to_numeric(df["numeric_value"], errors="coerce").isna() &
         (df["numeric_value"].astype(str).str.strip() != "")]

print(bad[["indicator_code", "country_name", "year", "numeric_value"]].head(20))