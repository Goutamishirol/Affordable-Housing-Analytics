import os
import pandas as pd
import matplotlib.pyplot as plt

# ----------------------------
# Configuration
# ----------------------------

INPUT_FILE = "Dataset/processed/master_oecd_affordable_housing_clean.csv"
OUTPUT_DIR = "Images/EDA"

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Loading dataset...")
df = pd.read_csv(INPUT_FILE, low_memory=False)

print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")

# ----------------------------
# Dataset Overview
# ----------------------------

print("\n========== DATASET INFO ==========")
print(df.info())

# ----------------------------
# Missing Values
# ----------------------------

missing = df.isnull().sum().sort_values(ascending=False)

plt.figure(figsize=(12,6))
missing.plot(kind="bar")
plt.title("Missing Values by Column")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/missing_values.png")
plt.close()

# ----------------------------
# Top Countries
# ----------------------------

plt.figure(figsize=(12,6))
df["country_name"].value_counts().head(15).plot(kind="bar")
plt.title("Top 15 Countries by Number of Records")
plt.ylabel("Records")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/top_countries.png")
plt.close()

# ----------------------------
# Top Indicators
# ----------------------------

plt.figure(figsize=(12,6))
df["indicator_code"].value_counts().plot(kind="bar")
plt.title("Records by Indicator")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/top_indicators.png")
plt.close()

# ----------------------------
# Theme Distribution
# ----------------------------

plt.figure(figsize=(12,6))
df["theme"].value_counts().plot(kind="bar")
plt.title("Theme Distribution")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/theme_distribution.png")
plt.close()

# ----------------------------
# Year Distribution
# ----------------------------

year_counts = (
    df["year"]
    .dropna()
    .astype(int)
    .value_counts()
    .sort_index()
)

plt.figure(figsize=(14,6))
year_counts.plot()
plt.title("Records by Year")
plt.ylabel("Records")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/year_distribution.png")
plt.close()

# ----------------------------
# Numeric Distribution
# ----------------------------

plt.figure(figsize=(10,6))
df["numeric_value"].dropna().hist(bins=50)
plt.title("Distribution of Numeric Values")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/numeric_distribution.png")
plt.close()

print("\nEDA Complete!")

print("\nGenerated Charts:")
for file in sorted(os.listdir(OUTPUT_DIR)):
    print("✓", file)