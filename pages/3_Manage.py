"""Add, edit and delete country records."""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login
from app_model.ui import page_header

st.set_page_config(page_title="Manage records", page_icon=":material/edit_note:", layout="wide")
require_login()
page_header(
    "Manage records",
    "Add a country, update a selected record or remove one after confirming it.",
    ":material/edit_note:",
)

conn = connect_database()
try:
    df = get_all_records(conn)
    columns = get_columns(conn) if not df.empty else []

    notice = st.session_state.pop("manage_notice", None)
    if notice:
        st.success(notice, icon=":material/check_circle:")

    if df.empty:
        st.info("There are no records to manage yet. Load the country data to get started.", icon=":material/info:")
        st.stop()

    st.caption(f"There are {len(df):,} country records in the database.")

    add_tab, edit_tab, delete_tab = st.tabs(["Add a record", "Edit a record", "Delete a record"])

    with add_tab:
        st.write("Enter a country and its statistics. Coordinates are optional if you do not have them.")
        with st.form("add_record_form", border=True):
            values = {}
            halves = st.columns(2)
            for index, column in enumerate(columns):
                area = halves[index % 2]
                label = column.replace("_", " ").capitalize()
                if column in {"latitude", "longitude"}:
                    values[column] = area.text_input(
                        label,
                        placeholder="Optional; leave blank if unknown",
                        help="Enter a coordinate only if you know it. The map will ignore blank locations.",
                    )
                elif pd.api.types.is_numeric_dtype(df[column]):
                    values[column] = area.number_input(label, min_value=0, value=0, step=1, format="%d")
                else:
                    values[column] = area.text_input(label)
            add_submitted = st.form_submit_button(
                "Add country record",
                type="primary",
                icon=":material/add:",
                width="stretch",
            )

        if add_submitted:
            if "country" in values and not values["country"].strip():
                st.error("Enter a country name before adding this record.", icon=":material/error:")
            else:
                try:
                    for coordinate in ("latitude", "longitude"):
                        if coordinate in values:
                            raw_coordinate = values[coordinate]
                            try:
                                values[coordinate] = float(raw_coordinate) if raw_coordinate else None
                            except ValueError as error:
                                raise ValueError(f"Enter a number for {coordinate}, or leave it blank.") from error
                    if values.get("latitude") is not None and not -90 <= values["latitude"] <= 90:
                        raise ValueError("Latitude must be between -90 and 90.")
                    if values.get("longitude") is not None and not -180 <= values["longitude"] <= 180:
                        raise ValueError("Longitude must be between -180 and 180.")
                    add_record(conn, values)
                    st.session_state["manage_notice"] = "The country record was added."
                    st.rerun()
                except ValueError as error:
                    st.error(str(error), icon=":material/error:")

    row_ids = df["row_id"].astype(int).tolist()

    def record_label(row_id):
        row = df.loc[df["row_id"] == row_id].iloc[0]
        country = row.get("country", "Country")
        continent = row.get("continent", "")
        detail = f" ({continent})" if pd.notna(continent) and continent else ""
        return f"#{row_id}  {country}{detail}"

    with edit_tab:
        st.write("Choose a country first, then select the value you want to change.")
        selected_id = st.selectbox("Country record", row_ids, format_func=record_label, key="edit_record_id")
        selected_row = df.loc[df["row_id"] == selected_id].iloc[0]
        column = st.selectbox(
            "Value to edit",
            columns,
            format_func=lambda name: name.replace("_", " ").capitalize(),
            key="edit_column",
        )
        current = selected_row[column]

        with st.form("edit_record_form", border=True):
            if column in {"latitude", "longitude"}:
                new_value = st.text_input(
                    f"New {column}",
                    value="" if pd.isna(current) else str(current),
                    placeholder="Optional; leave blank if unknown",
                )
            elif pd.api.types.is_numeric_dtype(df[column]):
                current_value = float(current) if pd.notna(current) else 0.0
                new_value = st.number_input(
                    f"New {column.replace('_', ' ')}",
                    min_value=0,
                    value=int(current_value),
                    step=1,
                    format="%d",
                )
            else:
                new_value = st.text_input(
                    f"New {column.replace('_', ' ')}",
                    value="" if pd.isna(current) else str(current),
                )
            edit_submitted = st.form_submit_button(
                "Save change",
                type="primary",
                icon=":material/save:",
                width="stretch",
            )

        if edit_submitted:
            valid_value = True
            if column in {"latitude", "longitude"}:
                try:
                    new_value = float(new_value) if new_value.strip() else None
                    lower, upper = (-90, 90) if column == "latitude" else (-180, 180)
                    if new_value is not None and not lower <= new_value <= upper:
                        raise ValueError(f"{column.capitalize()} must be between {lower} and {upper}.")
                except ValueError as error:
                    st.error(str(error), icon=":material/error:")
                    valid_value = False

            if valid_value and update_record(conn, int(selected_id), column, new_value):
                st.session_state["manage_notice"] = f"Updated {column.replace('_', ' ')} for {record_label(selected_id).split('  ', 1)[-1]}."
                st.rerun()
            elif valid_value:
                st.error("That record could not be found. Refresh the page and try again.", icon=":material/error:")

    with delete_tab:
        st.warning("Deleting a record cannot be undone. Check the selected country before confirming.", icon=":material/warning:")
        with st.form("delete_record_form", border=True):
            delete_id = st.selectbox("Country record to delete", row_ids, format_func=record_label, key="delete_record_id")
            confirmed = st.checkbox("I understand this record will be removed permanently.")
            delete_submitted = st.form_submit_button(
                "Delete selected record",
                type="primary",
                icon=":material/delete:",
                disabled=not confirmed,
            )

        if delete_submitted:
            if delete_record(conn, int(delete_id)):
                st.session_state["manage_notice"] = "The selected country record was deleted."
                st.rerun()
            else:
                st.error("That record could not be found. Refresh the page and try again.", icon=":material/error:")
finally:
    conn.close()
