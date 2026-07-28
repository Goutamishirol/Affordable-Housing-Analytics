import pandas as pd

master = pd.read_csv("Dataset/processed/master_oecd_affordable_housing.csv")

print("=" * 80)
print("Unique Attributes:", master["attribute"].nunique())
print("=" * 80)

bad = master[
    master["attribute"].fillna("").str.len() > 80
]

print("\nLong Attributes")
print(bad[["indicator_code", "attribute"]].drop_duplicates())

print("\nCountry Concatenation")
print(master[
    master["attribute"].fillna("").str.contains("FranceOthers|HungaryOthers", regex=True)
][["indicator_code", "attribute"]].drop_duplicates())

print("\nYear Attributes")
print(master[
    master["attribute"].fillna("").str.contains("^Year", regex=True)
][["indicator_code", "attribute"]].drop_duplicates())