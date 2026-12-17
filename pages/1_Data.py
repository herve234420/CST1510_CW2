"""Search, sort and download records from the database."""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login
from app_model.ui import page_header

st.set_page_config(page_title="Browse data", page_icon=":material/table_view:", layout="wide")
require_login()
page_header(
    "Browse data",
    "Find a country, sort the results and download the rows you are viewing.",
    ":material/table_view:",
)

conn = connect_database()
try:
    df = get_all_records(conn)
    if df.empty:
        st.info("There are no records to display yet. Load the country data to get started.", icon=":material/info:")
        st.stop()

    columns = get_columns(conn)
    country_index = columns.index("country") if "country" in columns else 0

    with st.container(border=True):
        st.subheader("Find and sort records")
        search_col, query_col, sort_col, direction_col = st.columns([1, 1.4, 1, 1])
        search_column = search_col.selectbox("Search in", columns, index=country_index)
        search_text = query_col.text_input(
            "Search for",
            placeholder="Type a country or value",
            type="search",
        )
        sort_column = sort_col.selectbox(
            "Sort by",
            df.columns,
            index=df.columns.get_loc("country") if "country" in df.columns else 0,
        )
        sort_order = direction_col.selectbox(
            "Order",
            ["A to Z / low to high", "Z to A / high to low"],
            index=0,
        )

    if search_text.strip():
        df = search_records(conn, search_column, search_text.strip())

    df = df.sort_values(sort_column, ascending=(sort_order == "A to Z / low to high"))
    total_records = count_records(conn)

    if df.empty:
        st.info("No records matched that search. Try another country or value.", icon=":material/search_off:")
    else:
        st.caption(f"Showing {len(df):,} of {total_records:,} records")
        with st.container(horizontal=True, vertical_alignment="center"):
            st.download_button(
                "Download these rows",
                data=df.to_csv(index=False),
                file_name="covid_country_records.csv",
                mime="text/csv",
                icon=":material/download:",
            )
            st.caption("The CSV contains the current search results in the selected order.")
        st.dataframe(
            df,
            hide_index=True,
            height=520,
            alt="Country-level COVID-19 records matching the current search and sort settings.",
        )
finally:
    conn.close()
