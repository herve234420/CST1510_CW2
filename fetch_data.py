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
RENAME = {"countryInfo_lat": "latitude", "countryInfo_long": "longitude"}
# Select the columns to keep.
KEEP = ["country", "continent", "cases", "deaths", "recovered",
        "tests", "population", "active", "latitude", "longitude"]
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
    df = df.rename(columns=RENAME)
    missing = set(MUST_HAVE) - set(df.columns)
    if missing:
        raise ValueError(f"API response is missing required columns: {', '.join(sorted(missing))}")
    for column in KEEP:
        if column not in df.columns:
            df[column] = None
    df = df[KEEP].copy()
    for column in KEEP:
        if column not in {"country", "continent"}:
            df[column] = pd.to_numeric(df[column], errors="coerce")
    df = df.dropna(subset=MUST_HAVE)
    return df

def save_data(df, path):
    """Save the cleaned table as a CSV file."""
    # Create the DATA folder if it does not exist.
    path.parent.mkdir(exist_ok=True)
    # Save the table without adding a row-number column.
    df.to_csv(path, index=False)
    # Display the number of records saved and the file location.
    print(f"Saved {len(df)} rows to {path}")


class CountryDataPipeline:
    """Fetch, clean and save country statistics as one reusable pipeline."""

    def __init__(self, url=URL, params=None, output_path=RAW_FILE):
        self.url = url
        self.params = dict(params or {})
        self.output_path = Path(output_path)

    def fetch(self):
        """Get and validate the API response as a table."""
        data = get_data(self.url, self.params)
        if data is None:
            return None
        if not isinstance(data, list):
            raise ValueError("Expected the API to return a list of country records.")
        try:
            return make_table(data, RECORDS_KEY)
        except (TypeError, ValueError) as error:
            raise ValueError("The API returned malformed country data.") from error

    def clean(self, table):
        """Return only app fields with valid required values."""
        return tidy_data(table)

    def run(self):
        """Fetch, clean and save data; return the cleaned table."""
        table = self.fetch()
        if table is None:
            return None
        cleaned = self.clean(table)
        save_data(cleaned, self.output_path)
        return cleaned

# Run the pipeline when this file is started directly.
if __name__ == '__main__':
    table = CountryDataPipeline().run()
    if table is not None:
        print(table.head())
