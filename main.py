
"""
main.py - Week 11: Home page for the CST1510 Data App.
Users can register, log in and log out here.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in
from app_model.users import get_user, login_user, register_user
from app_model.ui import account_sidebar, page_header


# Configure the application
st.set_page_config(
    page_title="COVID-19 data explorer",
    page_icon=":material/health_and_safety:",
    layout="wide"
)

# Initialise the user's session
init_session()

# Connect to the database
conn = connect_database()
create_user_table(conn)

# Check whether the user is logged in
if st.session_state["logged_in"]:
    username = st.session_state["username"]
    account_sidebar(username)
    page_header(
        f"Welcome back, {username}",
        "Choose what you would like to do with the country-level COVID-19 data.",
        ":material/waving_hand:",
    )

    st.subheader("Your workspace")
    cards = [
        ("Browse data", "Search, sort and download country records.", "pages/1_Data.py", ":material/table_view:"),
        ("Explore the dashboard", "Compare country statistics with charts and a map.", "pages/2_Dashboard.py", ":material/analytics:"),
        ("Manage records", "Add, edit or delete a country record.", "pages/3_Manage.py", ":material/edit_note:"),
        ("Ask the AI assistant", "Ask questions about the data summary.", "pages/4_Ask_AI.py", ":material/smart_toy:"),
        ("Account security", "Set up an authenticator code for sign-in.", "pages/5_Security.py", ":material/shield:"),
    ]
    for start in range(0, len(cards), 3):
        columns = st.columns(3)
        for column, card in zip(columns, cards[start:start + 3]):
            title, description, page, icon = card
            with column:
                with st.container(border=True, height="stretch"):
                    st.subheader(title, anchor=False)
                    st.caption(description)
                    st.page_link(page, label="Open", icon=icon)

else:
    account_sidebar()
    page_header(
        "COVID-19 data explorer",
        "Search country statistics, compare regions and manage your own data workspace.",
        ":material/health_and_safety:",
    )
    st.write("Sign in to continue, or create an account to get started.")

    # Keep sign-in and registration together in a single, easy-to-find panel.
    with st.container(border=True):
        login_tab, register_tab = st.tabs(["Sign in", "Create account"])

        # LOGIN SECTION
        with login_tab:

            with st.form("login_form", border=False):

                username = st.text_input("Username", autocomplete="username")
                password = st.text_input(
                    "Password",
                    type="password",
                    autocomplete="current-password",
                )
                otp_code = st.text_input(
                    "Authenticator code, if enabled",
                    max_chars=6,
                    help="Leave this blank unless you enabled two-step verification.",
                )

                submitted = st.form_submit_button(
                    "Sign in",
                    type="primary",
                    icon=":material/login:",
                    width="stretch",
                )

            if submitted:

                ok, message = login_user(conn, username, password, otp_code)

                if ok:

                    user = get_user(conn, username.strip())

                    # Save the user's login details
                    log_in(user[1], user[3])

                    # Take the user to the first useful task after sign-in.
                    st.switch_page("pages/1_Data.py")

                else:
                    st.error(message, icon=":material/error:")

        # REGISTRATION SECTION
        with register_tab:

            with st.form("register_form", border=False):

                new_name = st.text_input(
                    "Choose a username",
                    autocomplete="username",
                    help="Use 3–20 characters. Start with a letter, then use letters, numbers or underscores.",
                )

                new_password = st.text_input(
                    "Create a password",
                    type="password",
                    autocomplete="new-password",
                    help="Use 10 or more characters, including uppercase and lowercase letters, a number and a symbol.",
                )

                confirm = st.text_input(
                    "Confirm password",
                    type="password",
                    autocomplete="new-password",
                )

                registered = st.form_submit_button(
                    "Create account",
                    type="primary",
                    icon=":material/person_add:",
                    width="stretch",
                )

            if registered:

                if new_password != confirm:

                    st.error("The passwords do not match.", icon=":material/error:")

                else:

                    ok, message = register_user(conn, new_name, new_password)

                    if ok:
                        st.success(message, icon=":material/check_circle:")
                    else:
                        st.error(message, icon=":material/error:")


# Close the database connection
conn.close()
