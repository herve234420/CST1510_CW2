import sqlite3
from datetime import datetime, timezone

import pyotp

from app_model.schema import create_user_table
from app_model.users import (
    enable_otp,
    get_user,
    is_valid_hash,
    login_user,
    prepare_otp_setup,
    register_user,
)


def make_connection():
    connection = sqlite3.connect(":memory:")
    create_user_table(connection)
    return connection


def test_registration_stores_hash_and_login_checks_password():
    conn = make_connection()
    try:
        ok, _ = register_user(conn, "DemoUser", "StrongPass123!")
        assert ok
        stored = get_user(conn, "DemoUser")[2]
        assert stored != "StrongPass123!"
        assert is_valid_hash("StrongPass123!", stored)
        assert login_user(conn, "DemoUser", "WrongPass123!")[0] is False
        assert login_user(conn, "DemoUser", "x" * 100)[0] is False
        assert login_user(conn, "DemoUser", "StrongPass123!")[0] is True
    finally:
        conn.close()


def test_registration_rejects_weak_password_and_duplicate_username():
    conn = make_connection()
    try:
        assert register_user(conn, "DemoUser", "weak")[0] is False
        assert register_user(conn, "DemoUser", "StrongPass123!")[0] is True
        assert register_user(conn, "demouser", "StrongPass123!")[0] is False
    finally:
        conn.close()


def test_otp_requires_valid_code_and_prevents_code_reuse():
    conn = make_connection()
    try:
        assert register_user(conn, "DemoUser", "StrongPass123!")[0]
        secret = prepare_otp_setup(conn, "DemoUser")
        code = pyotp.TOTP(secret).now()
        assert enable_otp(conn, "DemoUser", code)
        assert login_user(conn, "DemoUser", "StrongPass123!")[0] is False

        # A newly generated code is accepted; a reused time-step code is rejected.
        new_code = pyotp.TOTP(secret).at(datetime.now(timezone.utc).timestamp() + 30)
        assert login_user(conn, "DemoUser", "StrongPass123!", new_code)[0] is True
        assert login_user(conn, "DemoUser", "StrongPass123!", new_code)[0] is False
    finally:
        conn.close()
