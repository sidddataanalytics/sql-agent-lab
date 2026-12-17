"""The safety guard: decide whether model-written SQL may be run.

AS400 analogy: like giving a user *USE (read-only) authority to a file -
they may look, never change. Alteryx analogy: a Filter tool placed before
the Output tool, so bad records never reach the database.
"""


def is_safe_select(sql: str) -> bool:
    """Return True only if `sql` is a single, read-only SELECT statement.

    Rules (all must hold for True):
    - Empty text, or text that is only spaces or comments, is unsafe.
    - It must start with the word SELECT (so "SELECTION" does not count),
      ignoring leading spaces, letter case and
      leading comments (both "-- line comments" and "/* block comments */").
    - Exactly one statement: a semicolon followed by more text is unsafe.
      One trailing semicolon at the very end (spaces after it are fine) is allowed.
    - Unsafe if it contains any of these as a whole word, in any letter case:
      INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, ATTACH, PRAGMA.
      "Whole word" means a column called created_at is fine, but the word
      DROP anywhere (even inside quotes) makes it unsafe. The guard is
      deliberately strict: refusing a harmless query is better than running
      a harmful one.
    - Never raises; always returns True or False.
    """
    raise NotImplementedError("TODO: learner implements this")
