"""Set up time-based one-time passwords for the signed-in account."""

import streamlit as st

from app_model.db import connect_database
from app_model.session import require_login
from app_model.users import enable_otp, get_user, prepare_otp_setup
from app_model.ui import page_header

st.set_page_config(page_title="Account security", page_icon=":material/shield:", layout="wide")
require_login()

username = st.session_state["username"]
page_header(
    "Account security",
    "Add a time-based code from an authenticator app as a second sign-in step.",
    ":material/shield:",
)

conn = connect_database()
try:
    user = get_user(conn, username)
    if user[5]:
        st.success("Two-step verification is on for this account.", icon=":material/verified_user:")
        st.caption("Your next sign-in will ask for the current six-digit code from your authenticator app.")
    else:
        setup_col, instructions_col = st.columns([1.4, 1])
        with setup_col:
            with st.container(border=True):
                st.subheader("Set up your authenticator")
                st.write("Add this key manually in Google Authenticator, Microsoft Authenticator or another TOTP app.")
                secret = prepare_otp_setup(conn, username)
                st.code(secret)
                st.caption("Keep this key private. It is shown only while setup is incomplete.")
                code = st.text_input("Current six-digit code", max_chars=6, help="Enter the code currently shown in your authenticator app.")
                if st.button("Enable two-step verification", type="primary", icon=":material/verified_user:", width="stretch"):
                    if enable_otp(conn, username, code):
                        st.success("Two-step verification is now on.", icon=":material/check_circle:")
                        st.rerun()
                    else:
                        st.error("That code was not accepted. Check the key and try the current code again.", icon=":material/error:")
        with instructions_col:
            with st.container(border=True):
                st.subheader("How it works")
                st.markdown(
                    "1. Open an authenticator app on your phone.\n"
                    "2. Add an account using the key shown here.\n"
                    "3. Enter its current six-digit code and enable verification.\n"
                    "4. Use a fresh code each time you sign in."
                )
finally:
    conn.close()
