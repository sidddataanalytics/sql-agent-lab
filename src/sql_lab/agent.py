"""The agent: plain-English question in, SQL and rows out, with retries.

`llm` is ANY function that takes a prompt string and returns text. In the
tests it is a scripted fake that returns prepared answers; later it could
wrap a real model. AS400 analogy: `llm` is like a program name passed as a
parameter - the agent CALLs whatever it is given. Alteryx analogy: the
retry loop is like an iterative macro that runs again with feedback until
it succeeds or reaches its maximum number of iterations.
"""

import sqlite3
from typing import Callable

# The building blocks you wrote earlier - the agent only joins them together.
from sql_lab.db import describe_schema
from sql_lab.prompts import build_sql_prompt
from sql_lab.runner import run_query
from sql_lab.sql_guard import is_safe_select


def ask_data(
    question: str,
    conn: sqlite3.Connection,
    llm: Callable[[str], str],
    max_retries: int = 2,
) -> dict:
    """Answer `question` from the database and return a result dictionary.

    Returns a dict with exactly these keys:
        "sql":   the last SQL text the model returned (str)
        "rows":  the result rows (list of tuples); [] if it failed
        "error": None on success, otherwise a str describing the last problem

    Rules:
    - Build the prompt from the question and describe_schema(conn), call llm()
      to get SQL (strip spaces around the reply), then run it with run_query.
    - If the SQL is unsafe or fails to run, send the error message back to the
      model in a NEW prompt (containing the question, the schema, the SQL that
      failed and the error text) and try again.
    - Retry at most `max_retries` times, so llm() is called at most
      1 + max_retries times. max_retries=0 means one attempt only.
    - When retries run out, return the error text in "error" - do NOT raise.
    - Unsafe SQL is never run, not even once.
    """
    raise NotImplementedError("TODO: learner implements this")
