"""Tests for sql_lab.db. They FAIL with NotImplementedError until you write db.py."""

import sqlite3

import pytest

from conftest import SAMPLE_CSV
from sql_lab.db import describe_schema, load_csv_to_sqlite


@pytest.fixture
def small_csv(tmp_path):
    """A 3-row CSV written to a temporary folder that pytest cleans up."""
    path = tmp_path / "mini.csv"
    path.write_text(
        "order_id,region,quantity,unit_price\n"
        "1,North,2,2.50\n"
        "2,South,1,4.75\n"
        "3,East,4,10.00\n"
    )
    return path


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    yield c
    c.close()


# Proves the function returns the number of data rows, not counting the header.
def test_load_returns_row_count(small_csv, conn):
    assert load_csv_to_sqlite(small_csv, conn, "orders") == 3


# Proves the table is created and the rows are really in it.
def test_load_creates_table_with_rows(small_csv, conn):
    load_csv_to_sqlite(small_csv, conn, "orders")
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 3


# Proves the CSV header becomes the column names, in order.
def test_load_uses_header_as_columns(small_csv, conn):
    load_csv_to_sqlite(small_csv, conn, "orders")
    cols = [row[1] for row in conn.execute("PRAGMA table_info(orders)")]
    assert cols == ["order_id", "region", "quantity", "unit_price"]


# Proves running the load twice does not duplicate rows.
def test_load_twice_does_not_duplicate(small_csv, conn):
    load_csv_to_sqlite(small_csv, conn, "orders")
    assert load_csv_to_sqlite(small_csv, conn, "orders") == 3
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 3


# Proves numbers are stored as numbers, so SUM gives a number, not text.
def test_load_stores_numbers_as_numbers(small_csv, conn):
    load_csv_to_sqlite(small_csv, conn, "orders")
    assert conn.execute("SELECT SUM(quantity) FROM orders").fetchone()[0] == 7
    assert conn.execute("SELECT typeof(unit_price) FROM orders LIMIT 1").fetchone()[0] == "real"


# Proves the real sample file loads all 60 rows.
def test_load_sample_file(conn):
    assert load_csv_to_sqlite(SAMPLE_CSV, conn, "orders") == 60


# Proves a missing file gives a clear FileNotFoundError.
def test_load_missing_file_raises(tmp_path, conn):
    with pytest.raises(FileNotFoundError):
        load_csv_to_sqlite(tmp_path / "nope.csv", conn, "orders")


# Proves an unsafe table name is refused before any SQL is built from it.
@pytest.mark.parametrize("bad_name", ["", "orders; DROP TABLE x", "1orders", "my table"])
def test_load_rejects_bad_table_name(small_csv, conn, bad_name):
    with pytest.raises(ValueError):
        load_csv_to_sqlite(small_csv, conn, bad_name)


# Proves the schema text names the table and every column.
def test_describe_schema_lists_table_and_columns(orders_conn):
    text = describe_schema(orders_conn)
    assert "orders" in text
    for col in ["order_id", "region", "product", "quantity", "unit_price", "order_date"]:
        assert col in text


# Proves the schema text includes column types, which help the model write SQL.
def test_describe_schema_includes_types(orders_conn):
    text = describe_schema(orders_conn).upper()
    assert "INTEGER" in text and "TEXT" in text and "REAL" in text


# Proves every table is listed when there is more than one.
def test_describe_schema_lists_all_tables(orders_conn):
    orders_conn.execute("CREATE TABLE regions (name TEXT, manager TEXT)")
    text = describe_schema(orders_conn)
    assert "orders" in text and "regions" in text and "manager" in text


# Proves an empty database gives an empty string, not an error.
def test_describe_schema_empty_database(conn):
    assert describe_schema(conn) == ""


# Proves describe_schema always returns text (a str).
def test_describe_schema_returns_str(orders_conn):
    assert isinstance(describe_schema(orders_conn), str)
