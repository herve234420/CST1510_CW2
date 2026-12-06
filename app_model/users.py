
"""
users.py - Week 10: manage users in the database.

Includes password hashing, registration, login,
and database operations.
"""

import sqlite3
import bcrypt


# Password functions from Week 9 

def generate_hash(password):
    """Convert a password into a secure bcrypt hash."""

    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)

    return hashed.decode("utf-8")

def is_valid_hash(password, hashed):
    """Check whether a password matches its stored hash."""

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


# Database operations 
def add_user(conn, username, password_hash, role="user"):
    """Add a user to the database."""

    cur = conn.cursor()

    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role)
    )

    conn.commit()


def get_user(conn, username):
    """Find one user by username."""

    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    return cur.fetchone()


def get_all_users(conn):
    """Return all users."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()

def update_role(conn, username, new_role):
    """Update a user's role."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET role = ? WHERE username = ?",
        (new_role, username)
    )
    conn.commit()
    return cur.rowcount

def delete_user(conn, username):
    """Delete a user by username."""

    cur = conn.cursor()
    cur.execute(
        "DELETE FROM users WHERE username = ?",
        (username,)
    )

    conn.commit()
    return cur.rowcount

# Registration and login

def register_user(conn, username, password):
    """Register a new user."""

    username = username.strip()

    if not username:
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    try:
        password_hash = generate_hash(password)
        add_user(conn, username, password_hash)
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Check a user's login details."""

    user = get_user(conn, username.strip())

    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"

    return False, "Wrong username or password."


# Migration from users.txt
def migrate_users_file(conn, path):
    """Move existing users from users.txt into the database."""
    if not path.exists():
        return 0

    added = 0

    with open(path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            line = line.strip()

            # Ignore empty lines.
            if not line:
                continue

            # Check that the line contains a username and hash.
            if "," not in line:
                raise ValueError(
                    f"Invalid user data on line {line_number}."
                )

            name, password_hash = line.split(",", 1)

            name = name.strip()
            password_hash = password_hash.strip()

            if not name or not password_hash:
                raise ValueError(
                    f"Missing username or password hash on line {line_number}."
                )

            # Do not insert an existing username again.
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1

    return added
