# sql-agent-lab

A beginner-friendly learning project: build a small **text-to-SQL agent**.
You type a plain-English question about a small database, for example
*"What is the total quantity sold per region?"*, and the program:

1. asks a language model to write a SQL query for it,
2. checks that the query is safe (read-only, one `SELECT`),
3. runs it on a SQLite database,
4. shows the rows - and if something went wrong, tells the model the error
   and lets it try again.

The project gives you the **skeleton, rules and tests**. Every function is an
empty stub that you implement yourself. The tests tell you when you are done.

> **Data notice:** `data/sample_orders.csv` is **synthetic**. It was generated
> from a fixed pattern (regions, products and quantities repeat in cycles,
> dates step by 5 days from 2025-01-01). It describes no real company,
> customer or sale.

> **No API keys, no API calls.** All tests use a scripted fake model, so
> everything runs offline.

## Status

| Module | What it does | Status |
|---|---|---|
| `src/sql_lab/db.py` | Load CSV into SQLite; describe the tables as text | stub |
| `src/sql_lab/sql_guard.py` | Decide whether SQL is a safe, single `SELECT` | stub |
| `src/sql_lab/prompts.py` | Build the prompt sent to the model | stub |
| `src/sql_lab/runner.py` | Run guarded SQL and return rows | stub |
| `src/sql_lab/agent.py` | Question -> SQL -> rows, with a retry loop | stub |
| `data/sample_orders.csv` | 60 synthetic orders | done (tested) |

Change "stub" to "done" as each module's tests pass.

## Setup (WSL 2 Ubuntu)

Each step below has a short note on what it does.

**1. Install the system tools** (Python's virtual-environment support, the
`pip` package installer and git). You only do this once per machine.

```bash
sudo apt update
```

```bash
sudo apt install python3-venv python3-pip git
```

**2. Get the code and move into the folder.**

```bash
git clone https://github.com/sidddataanalytics/sql-agent-lab.git
```

```bash
cd sql-agent-lab
```

**3. Create a virtual environment** - a private folder of Python packages
for this project only. AS400 analogy: a separate library list for one job,
so it never clashes with other projects.

```bash
python3 -m venv .venv
```

**4. Switch it on.** Your prompt will start with `(.venv)`. Do this every
time you open a new terminal for this project.

```bash
source .venv/bin/activate
```

**5. Install the one dependency, pytest** (the test runner).

```bash
pip install -r requirements.txt
```

**6. Run the tests.**

```bash
pytest
```

## What to expect

On a fresh copy you should see:

```
88 failed, 5 passed
```

- The **5 passing** tests are in `tests/test_sample_data.py`. They check the CSV.
- The **88 failing** tests all fail with `NotImplementedError: TODO: learner
  implements this`. That is correct: they are waiting for your code.

Work on one module at a time and run only its tests, for example:

```bash
pytest tests/test_sql_guard.py -v
```

When everything is implemented you will see `93 passed`.

## Where to read next

- [LEARNING.md](LEARNING.md) - what each folder and file is for.
- [docs/agent.md](docs/agent.md) - the text-to-SQL idea, the safety guard,
  the retry loop, and the order to implement things in.
