"""
Example MySQL Loader

Rename or copy this file to `load_mysql.py`
and replace the placeholder credentials with your own.
"""

import pandas as pd
from sqlalchemy import create_engine

# -----------------------------
# MySQL Connection Configuration
# -----------------------------

HOST = "localhost"
PORT = 3306
DATABASE = "housing_db"
USERNAME = "your_username"
PASSWORD = "your_password"

# -----------------------------
# Create Connection
# -----------------------------

engine = create_engine(
    f"mysql+pymysql://{USERNAME}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}"
)

print("Connected to MySQL successfully.")

# -----------------------------
# Load Dataset
# -----------------------------

df = pd.read_csv(
    "Dataset/processed/master_oecd_affordable_housing.csv"
)

# -----------------------------
# Upload to MySQL
# -----------------------------

df.to_sql(
    "housing_data",
    con=engine,
    if_exists="replace",   # change to "append" if needed
    index=False
)

print(f"Uploaded {len(df):,} rows successfully.")