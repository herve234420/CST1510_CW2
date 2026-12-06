
"""
db.py - Week 10: connect to the database.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open the database and return the connection."""

    # Create missing parent folders if necessary.
    path.parent.mkdir(parents=True, exist_ok=True)

    # Open the database.
    return sqlite3.connect(path)
