
"""
main.py - Week 11: Home page for the CST1510 Data App.
Users can register, log in and log out here.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user


# Configure the application
st.set_page_config(
    page_title="CST1510 Data App",
    layout="wide"
)

# Initialise the user's session
init_session()

# Connect to the database
conn = connect_database()
create_user_table(conn)

st.title("CST1510 Data App")


# Check whether the user is logged in
if st.session_state["logged_in"]:

    st.success(
        f"You are logged in as {st.session_state['username']}."
    )

    st.write("Welcome to the CST1510 Data App.")

    # Log out the current user
    if st.button("Log out"):
        log_out()
        st.rerun()

else:

    # Create login and registration tabs
    login_tab, register_tab = st.tabs(
        ["Log in", "Register"]
    )

    # LOGIN SECTION
    with login_tab:

        with st.form("login_form"):

            username = st.text_input("Username")
            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button("Log in")

        if submitted:

            ok, message = login_user(
                conn,
                username,
                password
            )

            if ok:

                user = get_user(conn, username.strip())

                # Save the user's login details
                log_in(user[1], user[3])

                # Redirect to the Data page
                st.switch_page("pages/1_Data.py")

            else:
                st.error(message)

    # REGISTRATION SECTION
    with register_tab:

        with st.form("register_form"):

            new_name = st.text_input("Choose a username")

            new_password = st.text_input(
                "Choose a password (8+ characters)",
                type="password"
            )

            confirm = st.text_input(
                "Confirm password",
                type="password"
            )

            registered = st.form_submit_button("Register")

        if registered:

            if new_password != confirm:

                st.error("The two passwords do not match.")

            else:

                ok, message = register_user(
                    conn,
                    new_name,
                    new_password
                )

                if ok:
                    st.success(message)
                else:
                    st.error(message)


# Close the database connection
conn.close()
