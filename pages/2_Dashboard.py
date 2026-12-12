"""display a dashboard of statistics and charts from the database."""
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login


# Configure the page
st.set_page_config(page_title="Dashboard", layout="wide")

# Protect the page
require_login()

st.title("Dashboard")
st.write("Explore statistics and charts from your database.")

# Connect to the database and load records
conn = connect_database()

try:
    df = get_all_records(conn)
finally:
    conn.close()


# Check whether the database contains records
if df.empty:
    st.info("The database is empty. Run python load_data.py first.")
    st.stop()


# Identify text and number columns
text_columns = list(
    df.select_dtypes(exclude="number").columns
)

number_columns = [
    column
    for column in df.select_dtypes("number").columns
    if column != "row_id"
]

# Check that the required columns are available
if not text_columns or not number_columns:
    st.error("The database needs both text and number columns.")
    st.stop()


# DASHBOARD FILTERS
st.sidebar.subheader("Dashboard Filters")

category = st.sidebar.selectbox(
    "Group by (text column)",
    text_columns
)

value = st.sidebar.selectbox(
    "Measure (number column)",
    number_columns
)


# Filter the records
choices = sorted(df[category].dropna().unique())

chosen = st.sidebar.multiselect(
    f"Show these {category} values",
    choices,
    default=choices
)

df = df[df[category].isin(chosen)].dropna(subset=[value])


# Check whether records match the filters
if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# DISPLAY STATISTICS
st.subheader("Key Statistics")

col1, col2, col3 = st.columns(3)

col1.metric("Total Rows", len(df))

col2.metric(
    f"Average {value}",
    round(df[value].mean(), 2)
)

col3.metric(
    f"Highest {value}",
    df[value].max()
)


# DISPLAY CHARTS
st.subheader("Data Visualisation")

left, right = st.columns(2)

left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())

right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())


# Display individual values
st.subheader(f"Every row: {value}")

st.line_chart(df[value].reset_index(drop=True))
