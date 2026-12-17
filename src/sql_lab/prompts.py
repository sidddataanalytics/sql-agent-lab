"""Prompt building: the written instructions sent to the language model.

Alteryx analogy: like the configuration panel of a tool - it tells the
model exactly what input it has (the schema), what is asked (the
question) and what shape of output is allowed (one SELECT statement).
"""


def build_sql_prompt(question: str, schema: str) -> str:
    """Return the prompt text that asks a model to turn `question` into SQL.

    Rules:
    - The prompt includes the full `schema` text, unchanged.
    - The prompt includes the `question` text, unchanged.
    - It tells the model to reply with ONE SELECT statement only and nothing
      else: no explanation, no markdown, no other statements.
    - An empty question, or one that is only spaces, raises ValueError.
    - Returns a str.
    """
    raise NotImplementedError("TODO: learner implements this")
