import sqlite3

from app_model.db import connect_database


def test_new_database_is_seeded_from_csv(tmp_path):
    csv_path = tmp_path / "raw.csv"
    csv_path.write_text(
        "country,continent,cases\nRwanda,Africa,12\nKenya,Africa,30\n",
        encoding="utf-8",
    )
    database_path = tmp_path / "new" / "app.db"

    conn = connect_database(database_path, csv_path=csv_path)
    try:
        rows = conn.execute("SELECT country, cases FROM records ORDER BY country").fetchall()
        assert rows == [("Kenya", 30), ("Rwanda", 12)]
    finally:
        conn.close()


def test_existing_records_table_is_not_replaced(tmp_path):
    database_path = tmp_path / "existing.db"
    conn = sqlite3.connect(database_path)
    conn.execute("CREATE TABLE records (country TEXT)")
    conn.execute("INSERT INTO records VALUES ('Keep me')")
    conn.commit()
    conn.close()

    conn = connect_database(database_path, csv_path=tmp_path / "not-used.csv")
    try:
        assert conn.execute("SELECT country FROM records").fetchone() == ("Keep me",)
    finally:
        conn.close()
