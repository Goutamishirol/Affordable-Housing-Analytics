import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# -----------------------------
# Load Dataset
# -----------------------------
df = pd.read_csv(
    BASE / "Dataset" / "processed" / "master_oecd_affordable_housing.csv",
    low_memory=False
)

images_dir = BASE / "Images" / "EDA"
images_dir.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("OECD Affordable Housing Dataset Overview")
print("=" * 60)

print(f"Rows               : {len(df):,}")
print(f"Columns            : {len(df.columns)}")
print(f"Countries          : {df['country_name'].nunique()}")
print(f"Indicators         : {df['indicator_code'].nunique()}")
print(f"Themes             : {df['theme'].nunique()}")
print(f"Dimensions         : {df['dimension'].nunique()}")
print(f"Year Range         : {int(df['year'].min())} - {int(df['year'].max())}")

print("\nMissing Values")
print(df.isnull().sum())

# -------------------------------------------------------
# 1. Records by Dimension
# -------------------------------------------------------
plt.figure(figsize=(8,5))

df["dimension"].value_counts().plot(kind="bar")

plt.title("Records by Dimension")
plt.ylabel("Records")

plt.tight_layout()

plt.savefig(images_dir/"records_by_dimension.png")
plt.close()

# -------------------------------------------------------
# 2. Top 15 Countries
# -------------------------------------------------------
plt.figure(figsize=(12,6))

(
    df["country_name"]
    .value_counts()
    .head(15)
    .plot(kind="bar")
)

plt.title("Top 15 Countries by Number of Records")

plt.tight_layout()

plt.savefig(images_dir/"top_countries.png")
plt.close()

# -------------------------------------------------------
# 3. Indicator Distribution
# -------------------------------------------------------
plt.figure(figsize=(12,8))

(
    df["indicator_code"]
    .value_counts()
    .plot(kind="bar")
)

plt.title("Records by Indicator")

plt.tight_layout()

plt.savefig(images_dir/"indicator_distribution.png")
plt.close()

# -------------------------------------------------------
# 4. Year Distribution
# -------------------------------------------------------
plt.figure(figsize=(10,5))

(
    df["year"]
    .dropna()
    .astype(int)
    .value_counts()
    .sort_index()
    .plot()
)

plt.title("Records by Year")

plt.tight_layout()

plt.savefig(images_dir/"year_distribution.png")
plt.close()

# -------------------------------------------------------
# 5. Numeric Value Distribution
# -------------------------------------------------------
plt.figure(figsize=(10,5))

df["standardized_value"].dropna().hist(bins=40)

plt.title("Distribution of Standardized Values")

plt.tight_layout()

plt.savefig(images_dir/"value_distribution.png")
plt.close()

# -------------------------------------------------------
# 6. Missing Values
# -------------------------------------------------------
plt.figure(figsize=(12,5))

df.isnull().sum().plot(kind="bar")

plt.title("Missing Values by Column")

plt.tight_layout()

plt.savefig(images_dir/"missing_values.png")
plt.close()

print("\nEDA completed successfully!")
print(f"Charts saved to: {images_dir}")