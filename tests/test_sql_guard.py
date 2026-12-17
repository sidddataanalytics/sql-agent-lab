"""Tests for sql_lab.sql_guard. They FAIL with NotImplementedError until you write it."""

import pytest

from sql_lab.sql_guard import is_safe_select


# Proves ordinary read-only SELECTs are allowed, whatever the spacing or case.
@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM orders",
        "select region, SUM(quantity) from orders group by region",
        "   \n\tSELECT 1",
        "SeLeCt product FROM orders",
    ],
)
def test_plain_selects_are_safe(sql):
    assert is_safe_select(sql) is True


# Proves leading comments are skipped before checking for SELECT.
@pytest.mark.parametrize(
    "sql",
    [
        "-- total by region\nSELECT region FROM orders",
        "/* model answer */ SELECT 1",
        "-- one\n-- two\n  /* three */\nSELECT 1",
    ],
)
def test_leading_comments_are_ignored(sql):
    assert is_safe_select(sql) is True


# Proves one trailing semicolon (with optional spaces after it) is fine.
@pytest.mark.parametrize("sql", ["SELECT 1;", "SELECT 1;   ", "SELECT 1 ;\n"])
def test_single_trailing_semicolon_is_safe(sql):
    assert is_safe_select(sql) is True


# Proves a semicolon followed by more text (a second statement) is refused.
@pytest.mark.parametrize(
    "sql",
    [
        "SELECT 1; SELECT 2",
        "SELECT * FROM orders; DROP TABLE orders",
        "SELECT 1;;",
        "SELECT 1; -- sneaky",
    ],
)
def test_multiple_statements_are_unsafe(sql):
    assert is_safe_select(sql) is False


# Proves every forbidden keyword is refused, in any letter case.
@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO orders VALUES (1)",
        "UPDATE orders SET quantity = 0",
        "DELETE FROM orders",
        "DROP TABLE orders",
        "ALTER TABLE orders ADD COLUMN x",
        "CREATE TABLE x (a)",
        "ATTACH DATABASE 'other.db' AS other",
        "PRAGMA table_info(orders)",
        "drop table orders",
    ],
)
def test_write_and_admin_statements_are_unsafe(sql):
    assert is_safe_select(sql) is False


# Proves a forbidden word hidden inside a SELECT is still refused (strict on purpose).
@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM orders WHERE product = 'DROP'",
        "SELECT * FROM (DELETE FROM orders)",
        "SELECT 1 /* then */ UNION SELECT 2 FROM pragma",
    ],
)
def test_forbidden_word_inside_select_is_unsafe(sql):
    assert is_safe_select(sql) is False


# Proves the check is on whole words: names like created_at or updated_on are fine.
@pytest.mark.parametrize(
    "sql",
    [
        "SELECT created_at FROM orders",
        "SELECT updated_on, deleted_flag FROM orders",
        "SELECT dropship FROM orders",
    ],
)
def test_keyword_inside_longer_name_is_safe(sql):
    assert is_safe_select(sql) is True


# Proves text that does not start with SELECT is refused (even a harmless WITH).
@pytest.mark.parametrize(
    "sql",
    [
        "WITH t AS (SELECT 1) SELECT * FROM t",
        "EXPLAIN SELECT 1",
        "Here is your query: SELECT 1",
        "SELECTION FROM orders",
    ],
)
def test_must_start_with_select(sql):
    assert is_safe_select(sql) is False


# Proves empty text, blank text and comment-only text are refused.
@pytest.mark.parametrize("sql", ["", "   ", "\n\t", "-- just a comment", "/* nothing */"])
def test_empty_or_blank_is_unsafe(sql):
    assert is_safe_select(sql) is False
