# Glossary

Fifteen terms used in this project, in alphabetical order. Each has a plain
definition, an AS400 or Alteryx analogy, and the file where you will meet it.

Three terms are **not yet named in the repo**: *allow-list*, *few-shot
example* and *hallucinated column*. For those, "Where" points to the file
where the idea appears, or where you would add it.

---

### Agent loop

- **Meaning:** a program that asks the model for an answer, tries it,
  checks what happened, and feeds the result back to the model for another
  try, until it succeeds or reaches a set limit.
- **Analogy (Alteryx):** an iterative macro with a maximum number of
  iterations. Each pass gets the previous pass's output as feedback.
- **Where:** `src/sql_lab/agent.py` (`ask_data` and `max_retries`). It is
  explained as "the retry loop" in `docs/agent.md`, section 3.

### Allow-list

- **Meaning:** a list of the only things that are permitted. Anything not
  on it is refused, even if nobody thought to forbid it.
- **Analogy (AS400):** an authorization list (`*AUTL`). Only the users
  named on it get in, and everyone else is excluded by default.
- **Where:** the word is not used in the repo. In `src/sql_lab/sql_guard.py`,
  the rule "must start with the word SELECT" acts as an allow-list of one
  statement type. The list of forbidden words (INSERT, DROP, ...) is the
  opposite, a *deny-list*. The guard uses both.

### Evaluation set

- **Meaning:** a fixed list of realistic questions with known correct
  answers, used to score how well the whole agent does its job.
- **Analogy (AS400):** the test deck of known input records you rerun after
  every program change, comparing the output each time.
- **Where:** `data/eval_questions.json`. It is explained in
  `docs/evaluation.md` and checked by `tests/test_eval_questions.py`.

### Expected rows

- **Meaning:** the exact result an evaluation question should produce,
  computed by running a correct query. The agent's answer counts as right
  when its rows match these.
- **Analogy (AS400):** the known-good output file you compare a new run
  against with CMPPFM.
- **Where:** the `expected_rows` field in `data/eval_questions.json`.

### Few-shot example

- **Meaning:** a sample question with its correct SQL, placed in the prompt
  so the model can copy the pattern and format before it answers the real
  question.
- **Analogy (AS400):** handing a new programmer two existing source members
  and saying "write the new one like these".
- **Where:** not used in the repo yet. If you add few-shot examples, they
  belong in `src/sql_lab/prompts.py` (`build_sql_prompt`).

### GROUP BY

- **Meaning:** the SQL clause that combines rows sharing the same value,
  such as the same region, into one row per value, so you can total or
  count each group.
- **Analogy (Alteryx):** the "Group By" action in a Summarize tool.
- **Where:** in many questions in `data/eval_questions.json`. There is a
  step-by-step walk-through in `docs/worked_example.md`, step 6.

### Guard

- **Meaning:** the check that reads model-written SQL and decides, *before
  anything runs*, whether it is a single, read-only SELECT.
- **Analogy (Alteryx):** a Filter tool placed in front of the Output Data
  tool. Only records on the True side reach the database.
- **Where:** `src/sql_lab/sql_guard.py` (`is_safe_select`), tested in
  `tests/test_sql_guard.py`.

### Hallucinated column

- **Meaning:** a column name the model has made up, or misremembered, that
  does not exist in the table, so the query fails with "no such column".
- **Analogy (AS400):** an RPG program that refers to a field not defined in
  the file's DDS. The compile fails because the name does not exist.
- **Where:** the term is not used in the repo. The idea appears as "a
  misspelt column" in `docs/agent.md`, section 3, and the test
  `test_default_allows_two_retries` in `tests/test_agent.py` feeds the
  agent `SELECT nope FROM orders`.

### HAVING

- **Meaning:** the SQL clause that filters *groups* after `GROUP BY` has
  totalled them, for example "only regions that sold more than 58 units".
- **Analogy (Alteryx):** a Filter tool placed *after* a Summarize tool. By
  contrast, `WHERE` is a Filter placed *before* it.
- **Where:** two questions in `data/eval_questions.json`: "Which regions
  sold more than 58 units in total?" and "Which products average at least
  4 units per order?".

### LIMIT

- **Meaning:** a cap on how many rows a query returns, such as only the top
  three.
- **Analogy (Alteryx):** a Sample tool set to "First N rows".
- **Where:** the SQL keyword is used in `data/eval_questions.json` ("Which
  three regions sold the most units?"). The same idea is the `limit`
  parameter of `run_query` in `src/sql_lab/runner.py`.

### Prompt

- **Meaning:** the complete text sent to the model, holding the schema, the
  question and the instructions about the answer format.
- **Analogy (Alteryx):** a tool's configuration panel. It says what comes
  in, what is wanted, and what shape the output must have.
- **Where:** `src/sql_lab/prompts.py` (`build_sql_prompt`), tested in
  `tests/test_prompts.py`.

### Read-only

- **Meaning:** allowed to look at data but never to add, change or delete
  it.
- **Analogy (AS400):** `*USE` object authority on a file. The user can
  read records but not update or delete them.
- **Where:** the rule in `src/sql_lab/sql_guard.py`, and the explanation in
  `docs/agent.md`, section 2.

### Schema

- **Meaning:** a description of the database's structure: its table names
  and each column's name and type, without any of the data.
- **Analogy (AS400):** the output of DSPFFD, the field descriptions of a
  file.
- **Where:** `src/sql_lab/db.py` (`describe_schema`). The schema line the
  model would see is shown in `docs/worked_example.md`, step 2.

### SELECT

- **Meaning:** the SQL statement that reads data, choosing which columns
  and rows to return. It is the only kind of statement this agent may run.
- **Analogy (AS400):** a Query/400 definition (RUNQRY), which reads and
  reports without changing the file.
- **Where:** everywhere. The rule that SQL must start with SELECT is in
  `src/sql_lab/sql_guard.py`.

### SQL injection

- **Meaning:** an attack where text from outside is pasted into a SQL
  statement and changes what the statement does. An example is a "name"
  of `orders; DROP TABLE x`.
- **Analogy (AS400):** building a command string from user input and
  running it with QCMDEXC. The input can smuggle in a second command.
- **Where:** the table-name rule in `src/sql_lab/db.py` (a table name
  "must never come from raw text"), tested with `"orders; DROP TABLE x"`
  in `tests/test_db.py`. A related attack, *prompt injection*, is
  explained in `docs/agent.md`, section 2.
