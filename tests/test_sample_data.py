"""Working tests for data/sample_orders.csv. These pass today.

They use only the standard csv module, not the sql_lab package.
"""

import csv

from conftest import SAMPLE_CSV

EXPECTED_COLUMNS = ["order_id", "region", "product", "quantity", "unit_price", "order_date"]


def read_rows():
    with open(SAMPLE_CSV, newline="") as f:
        return list(csv.DictReader(f))


# Proves the header has exactly the six agreed columns, in order.
def test_columns_are_as_agreed():
    with open(SAMPLE_CSV, newline="") as f:
        header = next(csv.reader(f))
    assert header == EXPECTED_COLUMNS


# Proves the file holds 60 data rows (header not counted).
def test_row_count_is_60():
    assert len(read_rows()) == 60


# Proves no row has a blank order_id.
def test_no_empty_order_id():
    assert all(row["order_id"].strip() for row in read_rows())


# Proves every order_id is unique, so it can act as a key.
def test_order_ids_are_unique():
    ids = [row["order_id"] for row in read_rows()]
    assert len(ids) == len(set(ids))


# Proves quantity is a positive whole number and unit_price a positive number.
def test_numbers_are_valid():
    for row in read_rows():
        assert int(row["quantity"]) > 0
        assert float(row["unit_price"]) > 0
