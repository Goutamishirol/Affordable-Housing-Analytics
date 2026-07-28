import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    BASE / "Dataset" / "processed" / "master_oecd_affordable_housing.csv",
    low_memory=False
)

summary = (
    df[["indicator_code", "indicator_name", "dimension"]]
    .drop_duplicates()
    .sort_values("indicator_code")
)

print(summary)

summary.to_csv(
    BASE / "Dataset" / "processed" / "indicator_summary.csv",
    index=False
)

print("\nSaved indicator_summary.csv")