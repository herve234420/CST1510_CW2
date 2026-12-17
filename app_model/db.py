
"""
db.py - Week 10: connect to the database.
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH, csv_path=None):
    """Open the database, seeding country records from the bundled CSV if needed."""

    # Create missing parent folders if necessary.
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    records_exist = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'records'"
    ).fetchone()
    csv_path = Path(csv_path) if csv_path else Path(__file__).parent.parent / "DATA" / "raw.csv"
    if not records_exist and csv_path.exists():
        pd.read_csv(csv_path).to_sql("records", conn, if_exists="replace", index=False)
    return conn
