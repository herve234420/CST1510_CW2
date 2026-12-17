
"""
users.py - Week 10: manage users in the database.

Includes password hashing, registration, login,
and database operations.
"""

import sqlite3
import re
import bcrypt
import pyotp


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

    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{2,19}", username):
        return False, "Use 3–20 characters for the username: start with a letter, then use letters, numbers or underscores."
    password_pattern = r"(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{10,}"
    if not re.fullmatch(password_pattern, password) or len(password.encode("utf-8")) > 72:
        return False, "Use at least 10 characters with a lowercase letter, uppercase letter, number and symbol (maximum 72 UTF-8 bytes)."
    try:
        password_hash = generate_hash(password)
        add_user(conn, username, password_hash)
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password, otp_code=""):
    """Check a user's login details."""

    # bcrypt rejects inputs longer than 72 UTF-8 bytes; treat these as invalid
    # credentials so a long submitted value cannot crash the sign-in page.
    if len(password.encode("utf-8")) > 72:
        return False, "Wrong username or password."

    user = get_user(conn, username.strip())

    if user is not None and is_valid_hash(password, user[2]):
        if user[5]:
            if not otp_code or not verify_otp(conn, user, otp_code):
                return False, "Enter the current code from your authenticator app."
        return True, "Welcome back!"

    return False, "Wrong username or password."


def prepare_otp_setup(conn, username):
    """Create or return the pending authenticator secret for a user."""
    user = get_user(conn, username)
    if user is None or user[5]:
        return None
    secret = user[4] or pyotp.random_base32()
    conn.execute("UPDATE users SET otp_secret = ? WHERE id = ?", (secret, user[0]))
    conn.commit()
    return secret


def verify_otp(conn, user, otp_code):
    """Verify a code once and record its time step to prevent reuse."""
    if not user or not user[4] or not otp_code:
        return False
    try:
        timecode = pyotp.TOTP(user[4]).verify_and_get_timecode(otp_code.strip(), valid_window=1)
    except (pyotp.OTPVerificationError, ValueError):
        return False
    cursor = conn.execute(
        "UPDATE users SET last_otp_timecode = ? "
        "WHERE id = ? AND (last_otp_timecode IS NULL OR last_otp_timecode < ?)",
        (timecode, user[0], timecode),
    )
    conn.commit()
    return cursor.rowcount == 1


def enable_otp(conn, username, otp_code):
    """Enable OTP after the user verifies the authenticator setup code."""
    user = get_user(conn, username)
    if user is None or user[5] or not verify_otp(conn, user, otp_code):
        return False
    conn.execute("UPDATE users SET otp_enabled = 1 WHERE id = ?", (user[0],))
    conn.commit()
    return True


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
