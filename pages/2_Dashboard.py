"""Show summary statistics, charts and country locations."""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.ui import page_header

st.set_page_config(page_title="Dashboard", page_icon=":material/analytics:", layout="wide")
require_login()
page_header(
    "Dashboard",
    "Compare country statistics, adjust the filters and explore the locations on the map.",
    ":material/analytics:",
)

conn = connect_database()
try:
    df = get_all_records(conn)
finally:
    conn.close()

if df.empty:
    st.info("The database is empty. Load the country data to see the dashboard.", icon=":material/info:")
    st.stop()

text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [
    column
    for column in df.select_dtypes("number").columns
    if column not in {"row_id", "latitude", "longitude"}
]
if not text_columns or not number_columns:
    st.error("This dashboard needs both category and numeric data columns.", icon=":material/error:")
    st.stop()

category_default = "continent" if "continent" in text_columns else text_columns[0]
measure_default = "cases" if "cases" in number_columns else number_columns[0]

with st.sidebar:
    st.subheader("Dashboard filters")
    category = st.selectbox(
        "Compare by",
        text_columns,
        index=text_columns.index(category_default),
        help="Choose how to group the countries in the charts.",
    )
    value = st.selectbox(
        "Statistic",
        number_columns,
        index=number_columns.index(measure_default),
        help="Choose which numeric field to compare.",
    )
    choices = sorted(df[category].dropna().unique().tolist())
    chosen = st.multiselect(
        f"Include {category} values",
        choices,
        default=choices,
        help="Clear a selection to focus on fewer groups.",
    )

if not chosen:
    st.info("Select at least one value in the sidebar to show the dashboard.", icon=":material/filter_alt:")
    st.stop()

filtered = df[df[category].isin(chosen)].dropna(subset=[value])
if filtered.empty:
    st.warning("No records match the selected filters. Choose another value in the sidebar.", icon=":material/filter_alt_off:")
    st.stop()

with st.container(horizontal=True):
    st.metric("Countries in view", f"{len(filtered):,}", border=True)
    st.metric(f"Average {value}", f"{filtered[value].mean():,.1f}", border=True)
    st.metric(f"Highest {value}", f"{filtered[value].max():,.0f}", border=True)

st.subheader("Compare groups")
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.markdown(f"**Records by {category}**")
        counts = filtered[category].value_counts().head(10).sort_values()
        st.bar_chart(counts, horizontal=True, alt=f"Number of country records for each {category} group.")
with right:
    with st.container(border=True):
        st.markdown(f"**Average {value} by {category}**")
        averages = filtered.groupby(category, observed=True)[value].mean().nlargest(10).sort_values()
        st.bar_chart(averages, horizontal=True, alt=f"Average {value} for the ten highest {category} groups.")

top_countries = filtered.nlargest(10, value)
with st.container(border=True):
    st.subheader(f"Top countries by {value}")
    st.dataframe(
        top_countries[[column for column in ["country", "continent", value] if column in top_countries.columns]],
        hide_index=True,
        alt=f"Ten countries with the highest {value} values in the current selection.",
    )

if {"latitude", "longitude"}.issubset(filtered.columns):
    map_df = filtered.dropna(subset=["latitude", "longitude"]).copy()
    map_df["latitude"] = pd.to_numeric(map_df["latitude"], errors="coerce")
    map_df["longitude"] = pd.to_numeric(map_df["longitude"], errors="coerce")
    map_df = map_df.dropna(subset=["latitude", "longitude"])
    st.subheader("Country locations")
    if map_df.empty:
        st.info("No country coordinates are available in this selection.", icon=":material/location_off:")
    else:
        st.map(
            map_df,
            latitude="latitude",
            longitude="longitude",
            height=460,
            alt="Map showing the locations of countries in the current dashboard selection.",
        )
elif "country" in filtered.columns:
    st.info(
        "The saved data does not include country coordinates yet. Run `python fetch_data.py` followed by `python load_data.py` to refresh it.",
        icon=":material/location_off:",
    )
