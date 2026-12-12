
import pandas as pd

from app_model.db import connect_database
from app_model.records import add_record

# Read the original CSV file
df = pd.read_csv("DATA/raw.csv")

# Connect to the database
conn = connect_database()

# Restore the missing first record
first_record = df.iloc[0].to_dict()

try:
    add_record(conn, first_record)
    print("First record restored successfully.")

finally:
    conn.close()
