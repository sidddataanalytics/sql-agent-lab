"""Working tests for data/eval_questions.json. These pass today.

They check the evaluation set itself, so you can trust it when you later
use it to score your agent. The CSV is loaded with plain csv + sqlite3,
NOT with the stub functions in src/, so these tests do not depend on
your code.
"""

import csv
import json
import re
import sqlite3

import pytest

from conftest import DATA_DIR, SAMPLE_CSV

EVAL_FILE = DATA_DIR / "eval_questions.json"
ITEMS = json.loads(EVAL_FILE.read_text())


@pytest.fixture(scope="module")
def sample_conn():
    """The 60-row sample CSV in an in-memory database, with explicit column types."""
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE orders (order_id INTEGER, region TEXT, product TEXT,"
        " quantity INTEGER, unit_price REAL, order_date TEXT)"
    )
    with open(SAMPLE_CSV, newline="") as f:
        rows = [
            (int(r["order_id"]), r["region"], r["product"],
             int(r["quantity"]), float(r["unit_price"]), r["order_date"])
            for r in csv.DictReader(f)
        ]
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", rows)
    yield conn
    conn.close()


# Proves the set has the agreed 15 questions.
def test_there_are_15_items():
    assert len(ITEMS) == 15


# Proves every item has exactly the keys question, sql and expected_rows.
def test_items_have_the_agreed_keys():
    for item in ITEMS:
        assert set(item) == {"question", "sql", "expected_rows"}


# Proves no question is repeated (ignoring letter case and outer spaces).
def test_questions_are_all_different():
    questions = [item["question"].strip().lower() for item in ITEMS]
    assert len(questions) == len(set(questions))


# Proves each reference SQL is a SELECT, the only kind the agent may run.
@pytest.mark.parametrize("item", ITEMS, ids=lambda i: i["question"])
def test_sql_starts_with_select(item):
    assert re.match(r"\s*SELECT\b", item["sql"], re.IGNORECASE)


# Proves each reference SQL, run on the sample data, gives exactly the stored rows.
@pytest.mark.parametrize("item", ITEMS, ids=lambda i: i["question"])
def test_sql_gives_expected_rows(sample_conn, item):
    actual = [list(row) for row in sample_conn.execute(item["sql"]).fetchall()]
    assert actual == item["expected_rows"]
