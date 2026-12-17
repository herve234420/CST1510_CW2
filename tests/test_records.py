import sqlite3
import pytest
import pandas as pd

from app_model.records import (
    add_record,
    count_records,
    get_all_records,
    load_csv,
    search_records,
    update_record,
    delete_record
)
from fetch_data import CountryDataPipeline, tidy_data

def test_add_record_increases_count():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE records "
            "(country TEXT, continent TEXT, cases INTEGER)"
        )

        before = count_records(conn)
        add_record(
            conn,
            {"country": "Kenya", "continent": "Africa", "cases": 100},
        )

        assert count_records(conn) == before + 1
    finally:
        conn.close()
def test_get_all_records_returns_row_id_and_country():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE records "
            "(country TEXT, continent TEXT, cases INTEGER)"
        )

        add_record(
            conn,
            {"country": "Kenya", "continent": "Africa", "cases": 100},
        )

        records = get_all_records(conn)

        assert len(records) == 1
        assert records.loc[0, "country"] == "Kenya"
        assert "row_id" in records.columns
    finally:
        conn.close()

def test_search_records_finds_matching_country():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE records "
            "(country TEXT, continent TEXT, cases INTEGER)"
        )
        add_record(conn, {"country": "Kenya", "continent": "Africa", "cases": 100})
        add_record(conn, {"country": "Rwanda", "continent": "Africa", "cases": 50})

        results = search_records(conn, "country", "Ken")

        assert len(results) == 1
        assert results.iloc[0]["country"] == "Kenya"
    finally:
        conn.close()

def test_search_records_rejects_unknown_column():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE records "
            "(country TEXT, continent TEXT, cases INTEGER)"
        )

        with pytest.raises(ValueError, match="Unknown column"):
            search_records(conn, "not_a_column", "Ken")

    finally:
        conn.close()


def test_search_treats_injection_like_text_as_a_value():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("CREATE TABLE records (country TEXT, continent TEXT, cases INTEGER)")
        add_record(conn, {"country": "Kenya", "continent": "Africa", "cases": 100})
        results = search_records(conn, "country", "' OR 1=1 --")
        assert results.empty
        assert count_records(conn) == 1
    finally:
        conn.close()
def test_load_csv_loads_all_rows(tmp_path):
    csv_file = tmp_path / "countries.csv"
    csv_file.write_text(
        "country,continent,cases\nKenya,Africa,100\nRwanda,Africa,50\n",
        encoding="utf-8",
    )

    conn = sqlite3.connect(":memory:")
    try:
        loaded_count = load_csv(conn, csv_file)

        assert loaded_count == 2
        assert count_records(conn) == 2
    finally:
        conn.close()

def test_update_record_changes_existing_value():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE records "
            "(country TEXT, continent TEXT, cases INTEGER)"
        )
        add_record(
            conn,
            {"country": "Kenya", "continent": "Africa", "cases": 100},
        )

        row_id = int(get_all_records(conn).iloc[0]["row_id"])
        updated_count = update_record(conn, row_id, "cases", 120)
        updated_record = get_all_records(conn).iloc[0]

        assert updated_count == 1
        assert updated_record["cases"] == 120
    finally:
        conn.close()

def test_delete_record_removes_existing_record():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE records "
            "(country TEXT, continent TEXT, cases INTEGER)"
        )
        add_record(
            conn,
            {"country": "Kenya", "continent": "Africa", "cases": 100},
        )

        row_id = int(get_all_records(conn).iloc[0]["row_id"])
        deleted_count = delete_record(conn, row_id)

        assert deleted_count == 1
        assert count_records(conn) == 0
    finally:
        conn.close()

def test_delete_missing_record_returns_zero():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE records "
            "(country TEXT, continent TEXT, cases INTEGER)"
        )

        deleted_count = delete_record(conn, 999)

        assert deleted_count == 0
        assert count_records(conn) == 0
    finally:
        conn.close()


def test_country_pipeline_cleans_and_saves_csv(tmp_path, monkeypatch):
    import fetch_data

    monkeypatch.setattr(fetch_data, "get_data", lambda url, params: [
        {"country": "Kenya", "continent": "Africa", "cases": "12",
         "countryInfo": {"lat": -1.2, "long": 36.8}}
    ])
    output = tmp_path / "nested" / "countries.csv"
    result = CountryDataPipeline(output_path=output).run()

    assert result.loc[0, "cases"] == 12
    assert result.loc[0, "latitude"] == -1.2
    assert output.exists()
    assert "Kenya" in output.read_text(encoding="utf-8")


def test_country_pipeline_rejects_unexpected_response(monkeypatch):
    import fetch_data

    monkeypatch.setattr(fetch_data, "get_data", lambda url, params: {"countries": []})
    with pytest.raises(ValueError, match="Expected the API to return a list"):
        CountryDataPipeline().fetch()


def test_tidy_data_rejects_missing_required_column():
    with pytest.raises(ValueError, match="missing required columns"):
        tidy_data(pd.DataFrame([{"country": "Kenya", "cases": 12}]))
