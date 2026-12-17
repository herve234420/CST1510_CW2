"""Small helpers for a consistent Streamlit interface."""

import streamlit as st


def page_header(title, description, icon):
    """Show a consistent page title and short description."""
    st.title(title, icon=icon)
    st.caption(description)


def account_sidebar(username=None):
    """Show consistent page links and account actions in the sidebar."""
    from app_model.session import log_out

    with st.sidebar:
        st.markdown("### COVID-19 data")
        st.page_link("main.py", label="Home", icon=":material/home:")
        st.page_link("pages/1_Data.py", label="Browse data", icon=":material/table_view:")
        st.page_link("pages/2_Dashboard.py", label="Dashboard", icon=":material/analytics:")
        st.page_link("pages/3_Manage.py", label="Manage records", icon=":material/edit_note:")
        st.page_link("pages/4_Ask_AI.py", label="Ask AI", icon=":material/smart_toy:")
        st.page_link("pages/5_Security.py", label="Account security", icon=":material/shield:")
        st.divider()
        if username:
            st.caption("Signed in as")
            st.markdown(f"**{username}**")
            if st.button("Log out", icon=":material/logout:", width="stretch", key="sidebar_logout"):
                log_out()
                st.switch_page("main.py")
        else:
            st.caption("Sign in to access your data workspace.")
