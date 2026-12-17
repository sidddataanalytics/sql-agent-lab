"""Tests for sql_lab.agent. They FAIL with NotImplementedError until you write it.

No real model is used. ScriptedLLM is a fake "model" that returns prepared
answers in order and records every prompt it was sent - like a test stub
program on the AS400 that returns canned values.
"""

from sql_lab.agent import ask_data

GOOD_SQL = "SELECT region, SUM(quantity) FROM orders GROUP BY region ORDER BY region"
GOOD_ROWS = [("East", 3), ("North", 7), ("South", 1)]
QUESTION = "What is the total quantity per region?"


class ScriptedLLM:
    """A fake model: each call returns the next prepared reply."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        if not self.replies:
            raise AssertionError("the agent called the model more times than allowed")
        return self.replies.pop(0)


# Proves the result is a dict with exactly the keys sql, rows and error.
def test_result_has_expected_keys(orders_conn):
    result = ask_data(QUESTION, orders_conn, ScriptedLLM([GOOD_SQL]))
    assert set(result) == {"sql", "rows", "error"}


# Proves the happy path: good SQL first time gives rows, no error, one model call.
def test_success_on_first_try(orders_conn):
    llm = ScriptedLLM([GOOD_SQL])
    result = ask_data(QUESTION, orders_conn, llm)
    assert result == {"sql": GOOD_SQL, "rows": GOOD_ROWS, "error": None}
    assert len(llm.prompts) == 1


# Proves the first prompt contains the question and the database schema.
def test_first_prompt_has_question_and_schema(orders_conn):
    llm = ScriptedLLM([GOOD_SQL])
    ask_data(QUESTION, orders_conn, llm)
    assert QUESTION in llm.prompts[0]
    assert "orders" in llm.prompts[0] and "quantity" in llm.prompts[0]


# Proves spaces and newlines around the model's reply are stripped.
def test_reply_is_stripped(orders_conn):
    result = ask_data(QUESTION, orders_conn, ScriptedLLM(["\n  " + GOOD_SQL + "  \n"]))
    assert result["sql"] == GOOD_SQL
    assert result["rows"] == GOOD_ROWS


# Proves a failing query is retried, and the retry prompt carries the error message.
def test_retry_after_sqlite_error(orders_conn):
    llm = ScriptedLLM(["SELECT * FROM order_table", GOOD_SQL])
    result = ask_data(QUESTION, orders_conn, llm)
    assert result["rows"] == GOOD_ROWS and result["error"] is None
    assert len(llm.prompts) == 2
    assert "no such table" in llm.prompts[1].lower()
    assert "SELECT * FROM order_table" in llm.prompts[1]


# Proves the retry prompt still contains the original question.
def test_retry_prompt_keeps_question(orders_conn):
    llm = ScriptedLLM(["SELECT * FROM order_table", GOOD_SQL])
    ask_data(QUESTION, orders_conn, llm)
    assert QUESTION in llm.prompts[1]


# Proves unsafe SQL is never run and triggers a retry instead.
def test_unsafe_sql_is_retried_not_run(orders_conn):
    llm = ScriptedLLM(["DELETE FROM orders", GOOD_SQL])
    result = ask_data(QUESTION, orders_conn, llm)
    assert result["rows"] == GOOD_ROWS
    assert orders_conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4
    assert len(llm.prompts) == 2


# Proves that when retries run out, an error is returned (not raised) and nothing is run.
def test_gives_up_after_max_retries(orders_conn):
    llm = ScriptedLLM(["DROP TABLE orders"] * 3)
    result = ask_data(QUESTION, orders_conn, llm, max_retries=2)
    assert len(llm.prompts) == 3
    assert result["rows"] == []
    assert isinstance(result["error"], str) and result["error"]
    assert result["sql"] == "DROP TABLE orders"
    assert orders_conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4


# Proves max_retries=0 means exactly one attempt.
def test_zero_retries_means_one_attempt(orders_conn):
    llm = ScriptedLLM(["SELECT * FROM order_table"])
    result = ask_data(QUESTION, orders_conn, llm, max_retries=0)
    assert len(llm.prompts) == 1
    assert result["error"]


# Proves the default allows 2 retries: success on the third attempt still works.
def test_default_allows_two_retries(orders_conn):
    llm = ScriptedLLM(["SELECT nope FROM orders", "UPDATE orders SET quantity = 0", GOOD_SQL])
    result = ask_data(QUESTION, orders_conn, llm)
    assert result["rows"] == GOOD_ROWS and result["error"] is None
    assert len(llm.prompts) == 3


# Proves the agent stops calling the model once it has succeeded.
def test_stops_after_success(orders_conn):
    llm = ScriptedLLM([GOOD_SQL, "SELECT 'should not be used'"])
    ask_data(QUESTION, orders_conn, llm)
    assert len(llm.prompts) == 1
