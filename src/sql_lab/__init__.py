"""sql_lab - a beginner text-to-SQL agent, built one small module at a time.

Modules, in the order you implement them:

    db.py         load a CSV into SQLite, describe the tables as text
    sql_guard.py  decide whether a piece of SQL is a safe, read-only SELECT
    prompts.py    write the instructions (the "prompt") sent to the model
    runner.py     run a query after the guard has approved it
    agent.py      tie it together: question -> prompt -> SQL -> rows, with retries

AS400 analogy: this folder is a library, each .py file is a source member,
and each function is a subprocedure you will write.
"""

__version__ = "0.1.0"
