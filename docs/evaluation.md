# Evaluating the agent: the question set

`data/eval_questions.json` holds 15 questions about the sample orders, each
with a correct SQL query and the exact rows that query returns. This page
explains what that file is for, why it checks *rows* rather than *SQL
text*, how you will use it to score your agent, and how to add questions.

## 1. What an evaluation set is

Unit tests (the `tests/test_*.py` files) check each function against its
rules. They answer: *does my code do what the docstring says?*

An **evaluation set** answers a different question: *how good is the whole
agent at its real job?* It is a fixed list of realistic questions, each with
a known correct answer. You run the agent on all of them and count how many
it gets right.

- *AS400 analogy:* the test deck you kept for a big program change, with
  known input records and the known-good output file. After the change you
  run the deck again and compare outputs (as you would with CMPPFM). Same
  inputs, same expected outputs, every time.
- *Alteryx analogy:* a workflow with a Test tool set to "Expect Equal",
  comparing the output stream with a saved known-good dataset.

Because a model's answers vary, you never trust one lucky question. You
trust a score over the whole set, such as "12 out of 15", and you watch
whether it goes up or down when you change the prompt or the retry rules.

Each item in the file looks like this:

```json
{
  "question": "How many orders were placed in March 2025?",
  "sql": "SELECT COUNT(*) FROM orders WHERE order_date >= '2025-03-01' AND order_date < '2025-04-01'",
  "expected_rows": [[6]]
}
```

- `question`: what a user would type, in everyday words.
- `sql`: one correct reference answer, for people to read.
- `expected_rows`: the result of that SQL on `data/sample_orders.csv`.
  JSON has no tuples, so each row is a list.

The set covers counts, sums, averages, GROUP BY, ORDER BY with LIMIT, date
filters, HAVING (two questions) and a computed column `quantity * unit_price`
(two questions). Money is rounded to 2 decimal places in the SQL.

### How the expected rows were made

They were **not typed by hand**. Each SQL statement was run on the CSV,
loaded into an in-memory SQLite database with Python's `csv` and `sqlite3`
modules, and the results were saved. `tests/test_eval_questions.py` repeats
that work every time `pytest` runs: it loads the CSV the same way, runs every
`sql`, and checks the rows still match. It also checks that every `sql`
starts with SELECT and that no question appears twice. So if the data or a
query changes, the test tells you.

## 2. Why the rows count, not the SQL text

There are many correct ways to write the same query. For "How many orders
were placed in March 2025?", all of these give `[[6]]`:

```sql
SELECT COUNT(*) FROM orders WHERE order_date >= '2025-03-01' AND order_date < '2025-04-01'
SELECT COUNT(*) FROM orders WHERE order_date BETWEEN '2025-03-01' AND '2025-03-31'
SELECT COUNT(order_id) FROM orders WHERE strftime('%Y-%m', order_date) = '2025-03'
```

If you graded by comparing SQL text, your agent would be marked wrong for
the second and third, even though they are right. The opposite also
happens: a query can *look* almost identical to the reference and still be
wrong (`>` instead of `>=`).

So the score uses **execution accuracy**: run the agent's SQL and compare
its rows with `expected_rows`. The reference `sql` is there to explain the
answer and to rebuild the rows. It is not the thing being matched.

- *AS400 analogy:* when you rewrote an RPG program, you did not compare the
  new source member with the old one. You compared the output files.
- *Alteryx analogy:* two workflows built with different tools (a Summarize
  tool versus a Formula and a Filter) are equally right if their outputs
  match.

## 3. How you will score your agent later

Once `ask_data` passes its unit tests, you can write a small scoring script
of your own. Here is the outline. Writing it is your exercise.

1. Load `data/sample_orders.csv` into an in-memory database (your own
   `load_csv_to_sqlite` will do this by then).
2. Read `data/eval_questions.json` with `json.load`.
3. For each item, call `ask_data(item["question"], conn, llm)`.
4. Compare the agent's `rows` with `expected_rows`. Convert each tuple to a
   list first (`[list(r) for r in rows]`), because JSON stores rows as lists.
5. Count the matches. Score = matches / 15.
6. Also record the questions that ended with an `error`, and how many
   retries each one needed. These show you *where* the agent struggles.

Things to decide when comparing rows:

- **Order.** If the question says "highest first" or "top three", the order
  is part of the answer, so compare as-is. If it does not (for example, "units
  per product"), the model may order rows differently and still be right.
  Comparing *sorted* rows is fairer there.
- **Column names don't matter.** `SUM(quantity) AS units` and
  `SUM(quantity) AS total` give the same rows. Only values are compared.
- **Rounding.** Money is rounded in the reference SQL. If the agent does not
  round, computer arithmetic can leave tiny tails. In this data, order 1035's
  `quantity * unit_price` comes back as `51.800000000000004`, not `51.8`.
  Either tell the
  model to round in your prompt, or allow a tiny difference when comparing
  numbers.
- **Fake versus real model.** With a `ScriptedLLM` the score only shows that
  your scoring script works. The score becomes meaningful when the `llm`
  is a real model. Keep that for later, with your own personal account.

## 4. How to add a question

1. **Write the question as a user would.** Everyday words, one clear
   meaning. If order matters, say so ("highest first").
2. **Avoid ties.** For "top N" questions, check that no two values tie at
   the cut-off. Otherwise two correct answers could return different rows.
   (In this data, January and May both have 28 units, so "the month with the
   most units" has no single answer.)
3. **Write the reference SQL** and round money with `ROUND(..., 2)`.
4. **Get the rows by running the SQL, never by typing them.** An easy way:
   add the item with `"expected_rows": []` and run
   `pytest tests/test_eval_questions.py -v`. The failure message shows the
   actual rows the SQL returned. Check by hand that they really answer
   the question, then copy them in.
5. **Update the count.** `test_there_are_15_items` checks for exactly 15.
   Change the number in the same commit, so the count is always deliberate.
6. Run `pytest` again. All the evaluation tests should pass.

Keep the data synthetic: the questions should ask only about
`data/sample_orders.csv`.
