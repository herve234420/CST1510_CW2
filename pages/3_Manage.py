
"""
3_Manage.py - Week 11: Add, edit and delete database records.
"""
import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    add_record,
    delete_record,
    get_all_records,
    get_columns,
    update_record
)
from app_model.session import require_login


# Configure the page
st.set_page_config(page_title="Manage", layout="wide")

# Only allow logged-in users
require_login()

st.title("Manage the Data")

# Connect to the database
conn = connect_database()

try:
    # Load the existing records
    df = get_all_records(conn)

    if df.empty:
        st.info("The database is empty. Run python load_data.py first.")
        st.stop()

    # Get the database columns
    columns = get_columns(conn)

    # Identify which columns contain numbers
    is_number = {
        column: pd.api.types.is_numeric_dtype(df[column])
        for column in columns
    }

    # Create three tabs
    add_tab, edit_tab, delete_tab = st.tabs(
        ["Add a row", "Edit a value", "Delete a row"]
    )

    # ADD A ROW
    with add_tab:

        with st.form("add_form"):

            values = {}

            for column in columns:

                if is_number[column]:
                    values[column] = st.number_input(
                        column,
                        value=0.0
                    )
                else:
                    values[column] = st.text_input(column)

            if st.form_submit_button("Add row"):
                add_record(conn, values)
                st.success("Row added successfully.")

    # EDIT A VALUE
    with edit_tab:

        row_id = st.number_input(
            "row_id (shown on the Data page)",
            min_value=1,
            step=1,
            key="edit_id"
        )

        column = st.selectbox(
            "Column to change",
            columns,
            key="edit_col"
        )

        if is_number[column]:
            new_value = st.number_input(
                "New value",
                value=0.0,
                key="edit_number"
            )
        else:
            new_value = st.text_input(
                "New value",
                key="edit_text"
            )

        if st.button("Save change"):

            if update_record(conn, int(row_id), column, new_value):
                st.success("Record updated successfully.")
            else:
                st.error("No record has that ID.")

    # DELETE A ROW
    with delete_tab:

        delete_id = st.number_input(
            "row_id of the row to delete",
            min_value=1,
            step=1,
            key="delete_id"
        )

        sure = st.checkbox("Yes, delete it for good")

        if st.button("Delete row", disabled=not sure):

            if delete_record(conn, int(delete_id)):
                st.success("Record deleted successfully.")
            else:
                st.error("No record has that ID.")

finally:
    # Close the database connection
    conn.close()
