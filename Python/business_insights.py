import os
import pandas as pd
import matplotlib.pyplot as plt

INPUT_FILE = "Dataset/processed/master_oecd_affordable_housing_clean.csv"
OUTPUT_DIR = "Images/BusinessInsights"

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT_FILE, low_memory=False)

# ---------------------------------------------------
# 1. Top 15 Countries by Number of Records
# ---------------------------------------------------
country_counts = df["country_name"].value_counts().head(15)

plt.figure(figsize=(12,6))
country_counts.plot(kind="bar")
plt.title("Top 15 Countries by Dataset Coverage")
plt.ylabel("Number of Records")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/top15_countries.png")
plt.close()

# ---------------------------------------------------
# 2. Top Indicators
# ---------------------------------------------------
indicator_counts = df["indicator_name"].value_counts().head(15)

plt.figure(figsize=(12,6))
indicator_counts.plot(kind="barh")
plt.title("Top Housing Indicators")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/top_indicators.png")
plt.close()

# ---------------------------------------------------
# 3. Theme Distribution
# ---------------------------------------------------
theme = df["theme"].value_counts()

plt.figure(figsize=(8,8))
theme.plot(kind="pie", autopct="%1.1f%%")
plt.ylabel("")
plt.title("Theme Distribution")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/theme_distribution.png")
plt.close()

# ---------------------------------------------------
# 4. Yearly Dataset Growth
# ---------------------------------------------------
years = (
    df["year"]
    .dropna()
    .astype(int)
    .value_counts()
    .sort_index()
)

plt.figure(figsize=(14,6))
years.plot(marker="o")
plt.title("Dataset Coverage by Year")
plt.xlabel("Year")
plt.ylabel("Records")
plt.grid(True)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/dataset_growth.png")
plt.close()

# ---------------------------------------------------
# 5. KPI Summary
# ---------------------------------------------------
summary = {
    "Total Records": len(df),
    "Countries": df["country_name"].nunique(),
    "Indicators": df["indicator_code"].nunique(),
    "Themes": df["theme"].nunique(),
    "Years": df["year"].nunique(),
    "Attributes": df["attribute"].nunique(),
}

print("\n================ KPI SUMMARY ================\n")

for k, v in summary.items():
    print(f"{k:20} : {v}")

print("\nBusiness Insights Charts Generated Successfully!")
