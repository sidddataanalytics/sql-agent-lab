"""Tests for sql_lab.runner. They FAIL with NotImplementedError until you write it."""

import sqlite3

import pytest

from sql_lab.runner import run_query


# Proves a safe SELECT returns its rows as a list of tuples.
def test_returns_list_of_tuples(orders_conn):
    rows = run_query(orders_conn, "SELECT region, quantity FROM orders ORDER BY order_id")
    assert rows == [("North", 2), ("South", 1), ("North", 5), ("East", 3)]


# Proves aggregate queries work and give the right numbers.
def test_aggregate_query(orders_conn):
    rows = run_query(
        orders_conn, "SELECT region, SUM(quantity) FROM orders GROUP BY region ORDER BY region"
    )
    assert rows == [("East", 3), ("North", 7), ("South", 1)]


# Proves `limit` caps how many rows come back.
def test_limit_caps_rows(orders_conn):
    assert len(run_query(orders_conn, "SELECT * FROM orders", limit=2)) == 2


# Proves the default limit is 100 rows.
def test_default_limit_is_100(orders_conn):
    orders_conn.executemany(
        "INSERT INTO orders (order_id) VALUES (?)", [(i,) for i in range(100, 250)]
    )
    assert len(run_query(orders_conn, "SELECT * FROM orders")) == 100


# Proves a limit larger than the result just returns all rows.
def test_limit_larger_than_result(orders_conn):
    assert len(run_query(orders_conn, "SELECT * FROM orders", limit=50)) == 4


# Proves a query with no matches returns an empty list, not an error.
def test_no_matches_returns_empty_list(orders_conn):
    assert run_query(orders_conn, "SELECT * FROM orders WHERE region = 'Mars'") == []


# Proves unsafe SQL is refused with ValueError.
@pytest.mark.parametrize(
    "sql", ["DELETE FROM orders", "SELECT 1; DROP TABLE orders", "", "UPDATE orders SET quantity=0"]
)
def test_unsafe_sql_raises(orders_conn, sql):
    with pytest.raises(ValueError):
        run_query(orders_conn, sql)


# Proves refused SQL is never run: the data is untouched afterwards.
def test_unsafe_sql_is_not_executed(orders_conn):
    with pytest.raises(ValueError):
        run_query(orders_conn, "DELETE FROM orders")
    assert orders_conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4


# Proves a limit below 1 is refused.
@pytest.mark.parametrize("limit", [0, -5])
def test_bad_limit_raises(orders_conn, limit):
    with pytest.raises(ValueError):
        run_query(orders_conn, "SELECT * FROM orders", limit=limit)


# Proves SQLite's own errors (e.g. a missing table) are passed on, for the agent to handle.
def test_sqlite_error_propagates(orders_conn):
    with pytest.raises(sqlite3.Error):
        run_query(orders_conn, "SELECT * FROM no_such_table")
