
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
        st.warning("Please log in first. Go to the Home page.")
        st.stop()

    st.sidebar.write(
        f"Logged in as **{st.session_state['username']}**"
    )
