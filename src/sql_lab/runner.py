"""Run a query, but only after the safety guard has approved it.

AS400 analogy: like a CL program that checks authority first and only then
calls RUNQRY. The guard is never skipped.
"""

import sqlite3

from sql_lab.sql_guard import is_safe_select  # use this - do not re-write the rules here


def run_query(conn: sqlite3.Connection, sql: str, limit: int = 100) -> list[tuple]:
    """Run a safe SELECT and return its rows as a list of tuples.

    Rules:
    - If is_safe_select(sql) is False, raise ValueError and run nothing.
    - Returns at most `limit` rows (fewer if the query has fewer).
    - `limit` must be 1 or more, otherwise raise ValueError.
    - If SQLite itself rejects the query (for example, a table that does not
      exist), let the sqlite3.Error propagate - the agent will catch it.
    - Each row is a tuple, e.g. ("North", 12).
    """
    raise NotImplementedError("TODO: learner implements this")
