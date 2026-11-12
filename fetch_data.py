"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Run it using: python fetch_data.py
"""
# Import Path to work with file and folder locations.
from pathlib import Path
# Import pandas to organise the data into a table.
import pandas as pd
# Import requests to get data from the API.
import requests

# Set the API address.
URL = "https://disease.sh/v3/covid-19/countries"
PARAMS = {}
# The API already returns a list of records.
RECORDS_KEY = None
# No column names need to be changed.
RENAME = {}
# Select the columns to keep.
KEEP = ["country", "continent", "cases", "deaths", "recovered",
        "tests", "population", "active"]
# Select columns that must not be empty.
MUST_HAVE = ["cases", "continent"]
# Set the location where the CSV file will be saved.
RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

# FUNCTIONS
def get_data(url, params):
    """Ask the API for data and return the JSON response."""
    try:
        # Send a request to the API.
        response = requests.get(url, params=params, timeout=15)
        # Check whether the request was successful.
        response.raise_for_status()
        # Convert the response into Python data.
        return response.json()
    except requests.RequestException as error:
        # Display an error if the request fails.
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the API data into a pandas table."""
    # Get the list of records from the response.
    records = data[records_key] if records_key else data\
    # Convert the records into a DataFrame.
    return pd.json_normalize(records, sep="_")

def tidy_data(df):
    """Rename, select and clean the table columns."""
    # Rename columns if necessary.
    df = df.rename(columns=RENAME)
    # Keep only the selected columns.
    df = df[KEEP]
    # Remove rows with missing required information.
    df = df.dropna(subset=MUST_HAVE)
    # Return the cleaned table.
    return df

def save_data(df, path):
    """Save the cleaned table as a CSV file."""
    # Create the DATA folder if it does not exist.
    path.parent.mkdir(exist_ok=True)
    # Save the table without adding a row-number column.
    df.to_csv(path, index=False)
    # Display the number of records saved and the file location.
    print(f"Saved {len(df)} rows to {path}")

# Run the functions when this file is started directly.
if __name__ == "__main__":

    # Get the data from the API.
    data = get_data(URL, PARAMS)
    # Continue only if the API request worked.
    if data is not None:
        # Convert the API data into a table.
        table = make_table(data, RECORDS_KEY)
        # Clean the table.
        table = tidy_data(table)
        # Display the first five records.
        print(table.head())
        # Save the cleaned table as a CSV file.
        save_data(table, RAW_FILE)