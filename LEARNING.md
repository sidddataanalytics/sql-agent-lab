# LEARNING.md - a tour of the project

This page explains what each folder and file is for. If you know the AS400
or Alteryx, the analogies in brackets map each piece to something familiar.

## The big picture

A Python project is a folder of plain text files. Python code lives in
`.py` files called **modules**; a folder of modules with an `__init__.py`
is a **package**. *(AS400: the package is a library, each module a source
member, each function a subprocedure.)*

Tests are small programs that call your code with known inputs and check
the outputs. *(Alteryx: like a Test tool or Browse tool that fails the
workflow when the numbers are wrong.)* You run all of them with one command,
`pytest`.

## Folder by folder

```
sql-agent-lab/
├── src/sql_lab/        the code you write
├── tests/              the checks that prove your code works
├── data/               the synthetic sample data
├── docs/               longer explanations
├── .github/workflows/  automatic test runs on GitHub
├── pyproject.toml      project settings
├── requirements.txt    packages to install
├── .env.example        template for local settings (no keys)
├── README.md           start here
└── LEARNING.md         this file
```

### `src/sql_lab/` - the package (your code)

Why `src/`? This "src layout" keeps importable code apart from tests and
data, so you cannot accidentally import something that only works from
your own folder.

| File | Purpose | Analogy |
|---|---|---|
| `__init__.py` | Marks the folder as a package; holds a short description | The library's description text |
| `db.py` | `load_csv_to_sqlite` and `describe_schema` | CPYFRMIMPF and DSPFFD / Alteryx Input Data tool |
| `sql_guard.py` | `is_safe_select`: is this SQL read-only and single? | *USE-only object authority / Alteryx Filter tool |
| `prompts.py` | `build_sql_prompt`: the instructions for the model | A tool's configuration panel |
| `runner.py` | `run_query`: check with the guard, then run | A CL program that checks authority, then calls RUNQRY |
| `agent.py` | `ask_data`: joins everything, with retries | An Alteryx iterative macro / a CL loop with MONMSG |

Every function has a **docstring** (the text in triple quotes under the
`def` line) that lists its rules. Read it before you write the function -
it is your specification.

### `tests/` - the checks

| File | What it checks |
|---|---|
| `conftest.py` | Shared test inputs ("fixtures"), e.g. a small in-memory database. pytest loads it automatically. |
| `test_sample_data.py` | The CSV file's columns, row count and IDs. **Passes today.** |
| `test_db.py` | `load_csv_to_sqlite` and `describe_schema` |
| `test_sql_guard.py` | `is_safe_select` - many safe and unsafe examples |
| `test_prompts.py` | `build_sql_prompt` |
| `test_runner.py` | `run_query` |
| `test_agent.py` | `ask_data`, using `ScriptedLLM`, a fake model with prepared answers |

Each test has a one-line comment above it saying what it proves. Read
tests as examples: they show exactly how each function is called and what
it must return.

The tests use an **in-memory** SQLite database (`":memory:"`). It lives
only while the test runs. *(AS400: a file in QTEMP.)*

### `data/`

`sample_orders.csv` - 60 **synthetic** retail orders with columns
`order_id, region, product, quantity, unit_price, order_date`, generated
from a repeating pattern. Not real data.

### `docs/`

`agent.md` - the concepts behind the agent and a step-by-step order for
implementing it.

### `.github/workflows/tests.yml`

Tells GitHub to run the tests on every pull request and every push to
`main`. Two jobs:

- **working code** - runs `tests/test_sample_data.py`; must always pass.
- **learner progress** - runs everything; allowed to fail while modules
  are still stubs. Open its log to see how many tests pass.

### Top-level files

- `pyproject.toml` - project name, Python version (3.10 or newer) and
  pytest settings. `pythonpath = ["src"]` lets tests `import sql_lab`
  without installing anything.
- `requirements.txt` - just `pytest`. The project code itself uses only
  Python's built-in modules: `sqlite3`, `csv` and `re`.
- `.env.example` - comments only. This project needs no keys.
- `.gitignore` - files git should never save, such as `.venv/` and `.env`.

## Words you will meet

| Word | Meaning |
|---|---|
| virtual environment (venv) | A private set of installed packages for one project |
| import | Use code from another module (`from sql_lab.db import describe_schema`) |
| type hint | `sql: str` says "sql is text"; `-> bool` says "returns True/False". Hints only - Python does not enforce them |
| exception | An error that stops the function, e.g. `ValueError`. *(AS400: an escape message)* |
| `raise` | Send an exception. *(AS400: SNDPGMMSG with *ESCAPE)* |
| `try` / `except` | Catch an exception and handle it. *(AS400: MONMSG)* |
| fixture | A ready-made test input supplied by pytest |
| `NotImplementedError` | The placeholder error in every stub until you write the code |
