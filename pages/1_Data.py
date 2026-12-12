
"""
1_Data.py - Week 11: View, search and sort database records.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    count_records,
    get_all_records,
    get_columns,
    search_records
)
from app_model.session import require_login


# Configure the page
st.set_page_config(page_title="Data", layout="wide")

# Only logged-in users can access this page
require_login()

st.title("Data")

# Connect to the database
conn = connect_database()

try:
    # Load all records from the database
    df = get_all_records(conn)

    # Check whether records are available
    if df.empty:
        st.info("There are no records available in the database.")
        st.stop()

    # SEARCH SECTION
    st.subheader("Search Records")

    left, right = st.columns([1, 2])

    search_column = left.selectbox(
        "Search in column",
        get_columns(conn)
    )

    search_text = right.text_input("Enter a value to search for")

    # Display only matching records
    if search_text:
        df = search_records(conn, search_column, search_text)

    # SORT SECTION
    st.subheader("Sort Records")

    sort_column = st.selectbox("Sort by", df.columns)

    largest_first = st.checkbox("Largest first", value=True)

    # Sort the records
    df = df.sort_values(
        sort_column,
        ascending=not largest_first
    )

    # DISPLAY RESULTS
    st.caption(
        f"Showing {len(df)} of {count_records(conn)} records"
    )

    st.dataframe(df, hide_index=True)

finally:
    # Always close the database connection
    conn.close()
