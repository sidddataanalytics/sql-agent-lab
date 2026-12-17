"""Shared test fixtures (pytest finds this file automatically).

A "fixture" is a ready-made test input. Here it is a small in-memory SQLite
database - like a QTEMP file on the AS400: it exists only while the test
runs and then disappears. It is built with plain sqlite3, not with your
db.py code, so these tests do not depend on each other.
"""

import sqlite3
from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SAMPLE_CSV = DATA_DIR / "sample_orders.csv"


@pytest.fixture
def orders_conn():
    """An in-memory database with a 4-row synthetic 'orders' table."""
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE orders (order_id INTEGER, region TEXT, product TEXT,"
        " quantity INTEGER, unit_price REAL, order_date TEXT)"
    )
    conn.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)",
        [
            (1, "North", "Widget", 2, 2.50, "2025-01-01"),
            (2, "South", "Gadget", 1, 4.75, "2025-01-06"),
            (3, "North", "Gizmo", 5, 10.00, "2025-01-11"),
            (4, "East", "Widget", 3, 2.50, "2025-01-16"),
        ],
    )
    conn.commit()
    yield conn
    conn.close()
