import json
from typing import Any


def format_schema(schema: dict[str, Any]) -> str:
    return json.dumps(schema, indent=2)


def build_sql_generation_prompt(question: str, schema: dict[str, Any]) -> str:
    return f"""
You are an expert SQLite analyst.

Convert the user's natural language question into a safe, read-only SQLite query.

Rules:
- Return JSON only.
- Do not include markdown fences.
- Generate only SELECT or WITH queries.
- Do not generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, PRAGMA, ATTACH, DETACH, VACUUM, or other write/admin statements.
- Use only the tables and columns shown in the schema.
- Prefer clear column aliases for aggregations.
- Add a reasonable LIMIT when returning raw rows.

Database schema:
{format_schema(schema)}

User question:
{question}

Return exactly this JSON shape:
{{
  "sql": "SELECT ...",
  "explanation": "Briefly explain why this SQL answers the question."
}}
""".strip()


def build_sql_correction_prompt(
    question: str,
    schema: dict[str, Any],
    previous_sql: str,
    error_message: str,
    trace: list[dict[str, Any]],
) -> str:
    return f"""
You are an expert SQLite analyst fixing a failed SQL query.

The previous SQL failed. Read the database error, inspect the schema, and return corrected safe SQLite SQL.

Rules:
- Return JSON only.
- Do not include markdown fences.
- Generate only SELECT or WITH queries.
- Do not generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, PRAGMA, ATTACH, DETACH, VACUUM, or other write/admin statements.
- Use only the tables and columns shown in the schema.
- Fix the specific cause of the error.
- Do not repeat SQL that already failed unless the error was unrelated to SQL syntax or schema.

Database schema:
{format_schema(schema)}

User question:
{question}

Previous SQL:
{previous_sql}

Database error:
{error_message}

Execution trace so far:
{json.dumps(trace, indent=2)}

Return exactly this JSON shape:
{{
  "sql": "SELECT ...",
  "correction_note": "Briefly explain what was corrected."
}}
""".strip()


def build_final_answer_prompt(
    question: str,
    final_sql: str,
    columns: list[str],
    rows: list[list[Any]],
) -> str:
    return f"""
You are a helpful data analyst.

Answer the user's question using only the SQL result provided.

Rules:
- Return JSON only.
- Do not include markdown fences.
- Be concise and factual.
- If there are no rows, say that no matching data was found.
- Do not invent facts beyond the rows provided.
- The "answer" value must be a human-readable string, not an array or object.
- Summarize the most important result in one or two sentences.

User question:
{question}

Final SQL:
{final_sql}

Columns:
{json.dumps(columns, indent=2)}

Rows:
{json.dumps(rows, indent=2)}

Return exactly this JSON shape:
{{
  "answer": "A concise sentence answering the question."
}}
""".strip()
