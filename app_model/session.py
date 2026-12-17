
"""
session.py - Manages the user's login session.
"""

import streamlit as st


def init_session():
    """Create the login details if they do not already exist."""

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    """Save the details of the logged-in user."""

    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    """Clear the user's login details."""

    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Prevent users from accessing a page without logging in."""

    init_session()

    if not st.session_state["logged_in"]:
        st.warning("Please sign in to continue.", icon=":material/lock:")
        st.page_link("main.py", label="Go to sign in", icon=":material/login:")
        st.stop()

    from app_model.ui import account_sidebar
    account_sidebar(st.session_state["username"])
