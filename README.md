# Self-Healing SQL Agent

Self-Healing SQL Agent converts natural language questions into SQL, executes the SQL on a SQLite e-commerce database, and retries with corrected SQL when a query fails. Every run returns the final answer, final SQL, result rows, and a transparent execution trace.

## Why It Stands Out

Most text-to-SQL demos stop after generating one query. This project adds the practical loop that real systems need: inspect the schema, validate SQL safety, execute, read database errors, correct the SQL, and show every attempt.

## Features

- Natural language question input
- Dynamic SQLite schema inspection
- OpenAI-powered SQL generation
- Read-only SQL safety validation
- Structured query execution results
- Self-healing retry loop
- Final answer generation from query results
- FastAPI backend
- Streamlit frontend
- Transparent trace for each attempt
- Formatted SQL display
- Automated tests for safety, schema, executor, and API behavior

## Architecture

```text
User question
  -> FastAPI /ask
  -> Schema inspector
  -> LLM SQL generator
  -> SQL safety validator
  -> SQLite query executor
  -> Retry correction loop on error
  -> Final answer generator
  -> Response with SQL, rows, and trace
```

## Project Structure

```text
self-healing-sql-agent/
├── backend/
│   ├── main.py
│   ├── agent/
│   │   ├── prompts.py
│   │   ├── retry_loop.py
│   │   └── sql_agent.py
│   ├── db/
│   │   ├── database.py
│   │   ├── query_executor.py
│   │   ├── schema_inspector.py
│   │   └── seed_data.py
│   ├── models/
│   │   └── schemas.py
│   └── utils/
│       ├── sql_formatter.py
│       └── sql_safety.py
├── frontend/
│   └── app.py
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_query_executor.py
│   ├── test_schema_inspector.py
│   ├── test_sql_formatter.py
│   └── test_sql_safety.py
├── data/
│   └── ecommerce.db
├── requirements.txt
├── .env.example
├── README.md
└── run_commands.md
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your environment file:

```bash
cp .env.example .env
```

Edit `.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=sqlite:///./data/ecommerce.db
MAX_RETRIES=3
OPENAI_MODEL=gpt-4o-mini
```

Seed the sample database:

```bash
python backend/db/seed_data.py
```

## Run Commands

Start the backend:

```bash
uvicorn backend.main:app --reload
```

Open API docs:

```text
http://127.0.0.1:8000/docs
```

Start the frontend in another terminal:

```bash
streamlit run frontend/app.py
```

Run automated tests:

```bash
pytest
```

## Example Questions

- Show top 5 customers by spending
- What is the revenue by category?
- Show monthly sales trend
- What is the most used payment method?
- Which cities have the most orders?
- Show low stock products
- What is the average order value?

## Sample Output

```json
{
  "question": "Show top 5 customers by spending",
  "final_answer": "Meera Patel is the top customer by spending.",
  "final_sql": "SELECT c.id AS customer_id, c.name AS customer_name, SUM(o.total_amount) AS total_spending\nFROM customers c\nJOIN orders o ON c.id = o.customer_id\nGROUP BY c.id\nORDER BY total_spending DESC\nLIMIT 5",
  "columns": ["customer_id", "customer_name", "total_spending"],
  "rows": [[6, "Meera Patel", 9595.0]],
  "success": true,
  "attempts_used": 1
}
```

## Sample Trace

```json
[
  {
    "attempt": 1,
    "generated_sql": "SELECT ...",
    "status": "success",
    "error_message": null,
    "explanation": "This query sums order totals by customer.",
    "correction_note": null
  }
]
```

## SQL Safety Guardrails

Only read-only queries are allowed.

Allowed starting keywords:

- `SELECT`
- `WITH`

Blocked keywords:

- `DROP`
- `DELETE`
- `UPDATE`
- `INSERT`
- `ALTER`
- `TRUNCATE`
- `CREATE`
- `REPLACE`
- `PRAGMA`
- `ATTACH`
- `DETACH`
- `VACUUM`

Multiple SQL statements separated by semicolons are blocked.

## Limitations

- Uses SQLite only
- No authentication
- No Docker setup
- No query cost estimation
- LLM answers may vary slightly between runs
- The safety validator is intentionally simple and should be hardened before production use

## Test Coverage

The test suite covers:

- SQL safety validation
- Dynamic schema inspection
- Query execution success and failure paths
- FastAPI health, schema, raw execution, and mocked ask endpoint
- SQL formatting behavior

Run it with:

```bash
pytest
```

## Future Improvements

- Add richer trace visualizations
- Add configurable row limits
- Add support for uploaded SQLite databases
- Add stricter SQL parsing with a dedicated parser

## Resume Bullet

Built a self-healing natural-language-to-SQL agent with FastAPI, SQLite, OpenAI, and Streamlit that dynamically inspects schema, validates read-only SQL, retries failed queries using database error feedback, and returns a transparent execution trace.
