"""Tests for sql_lab.prompts. They FAIL with NotImplementedError until you write it."""

import pytest

from sql_lab.prompts import build_sql_prompt

SCHEMA = "orders(order_id INTEGER, region TEXT, quantity INTEGER, unit_price REAL)"
QUESTION = "What is the total quantity per region?"


# Proves the prompt is returned as text.
def test_returns_str():
    assert isinstance(build_sql_prompt(QUESTION, SCHEMA), str)


# Proves the model is shown the full schema, unchanged.
def test_includes_schema():
    assert SCHEMA in build_sql_prompt(QUESTION, SCHEMA)


# Proves the model is shown the user's question, unchanged.
def test_includes_question():
    assert QUESTION in build_sql_prompt(QUESTION, SCHEMA)


# Proves the prompt asks for a SELECT statement.
def test_asks_for_select():
    assert "SELECT" in build_sql_prompt(QUESTION, SCHEMA)


# Proves the prompt tells the model to reply with that statement only.
def test_says_only_one_statement():
    text = build_sql_prompt(QUESTION, SCHEMA).lower()
    assert "only" in text
    assert "one" in text or "single" in text


# Proves different questions give different prompts (the question is really used).
def test_different_questions_differ():
    assert build_sql_prompt("How many orders?", SCHEMA) != build_sql_prompt("Which region?", SCHEMA)


# Proves an empty or blank question is refused with ValueError.
@pytest.mark.parametrize("question", ["", "   ", "\n"])
def test_empty_question_raises(question):
    with pytest.raises(ValueError):
        build_sql_prompt(question, SCHEMA)
