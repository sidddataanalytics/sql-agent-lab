"""Database helpers: load a CSV file into SQLite and describe the tables.

AS400 analogy: load_csv_to_sqlite is like CPYFRMIMPF (copy an import file
into a physical file), and describe_schema is like DSPFFD (display the
field descriptions) - but written out as plain text for a model to read.
"""

import sqlite3
from pathlib import Path


def load_csv_to_sqlite(csv_path: str | Path, conn: sqlite3.Connection, table: str) -> int:
    """Load every row of a CSV file into a SQLite table and return the row count.

    Rules:
    - The first line of the CSV is the header; its names become the column names.
    - The table is created by this function. If a table with that name already
      exists, it is replaced, so running the load twice does NOT duplicate rows.
    - Column types: a column whose values are all whole numbers is INTEGER;
      all numbers (some with decimals) is REAL; anything else is TEXT.
      Values are stored with that type, so SUM(quantity) works.
    - `table` must be a simple name (letters, digits, underscore, not starting
      with a digit). Anything else raises ValueError, because a table name
      cannot be passed as a "?" parameter and must never come from raw text.
    - A missing file raises FileNotFoundError.
    - Returns the number of data rows loaded (the header is not counted).
    """
    raise NotImplementedError("TODO: learner implements this")


def describe_schema(conn: sqlite3.Connection) -> str:
    """Return the database's tables and columns as plain text for a model to read.

    Rules:
    - Lists every user table (skip SQLite's own internal "sqlite_" tables).
    - For each table, shows the table name and each column's name and type.
    - Tables are listed in alphabetical order; columns in table order.
    - A database with no tables returns an empty string "".
    - Suggested layout (one line per table, but any clear text is fine):
          orders(order_id INTEGER, region TEXT, quantity INTEGER, ...)
    """
    raise NotImplementedError("TODO: learner implements this")
