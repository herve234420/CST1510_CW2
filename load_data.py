"""Load DATA/raw.csv into the SQLite records table."""

from pathlib import Path

from app_model.db import connect_database
from app_model.records import load_csv

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "DATA" / "raw.csv"

if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"{CSV_PATH} was not found. Run `python fetch_data.py` first."
    )

conn = connect_database()
try:
    row_count = load_csv(conn, CSV_PATH)
    print(f"Loaded {row_count} records from {CSV_PATH.name} into the database.")
finally:
    conn.close()
