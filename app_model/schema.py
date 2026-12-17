
"""
schema.py - Week 10: create the database tables.
"""


def create_user_table(conn):
    """Create the users table if it does not exist."""

    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user',
            otp_secret    TEXT,
            otp_enabled   INTEGER NOT NULL DEFAULT 0,
            last_otp_timecode INTEGER
        )
    """)

    # Add OTP fields to databases created by earlier versions of the app.
    existing = {row[1] for row in cur.execute("PRAGMA table_info(users)")}
    additions = {
        "otp_secret": "TEXT",
        "otp_enabled": "INTEGER NOT NULL DEFAULT 0",
        "last_otp_timecode": "INTEGER",
    }
    for column, definition in additions.items():
        if column not in existing:
            cur.execute(f"ALTER TABLE users ADD COLUMN {column} {definition}")

    conn.commit()
