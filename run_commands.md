# Run Commands

## Mac / Linux

Create environment:

```bash
cd self-healing-sql-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

If your system uses `python3`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Seed database:

```bash
python backend/db/seed_data.py
```

Run backend:

```bash
uvicorn backend.main:app --reload
```

Run frontend in a second terminal:

```bash
streamlit run frontend/app.py
```

## Windows PowerShell

Create environment:

```powershell
cd self-healing-sql-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Seed database:

```powershell
python backend/db/seed_data.py
```

Run backend:

```powershell
uvicorn backend.main:app --reload
```

Run frontend in a second terminal:

```powershell
streamlit run frontend/app.py
```

## Virtualenv Binary Commands

Use these if your shell cannot find `uvicorn` or `streamlit`.

Mac / Linux:

```bash
.venv/bin/uvicorn backend.main:app --reload
.venv/bin/streamlit run frontend/app.py
```

Windows PowerShell:

```powershell
.venv\Scripts\uvicorn.exe backend.main:app --reload
.venv\Scripts\streamlit.exe run frontend/app.py
```

## Test Commands

Seed data:

```bash
python backend/db/seed_data.py
```

Inspect schema:

```bash
python backend/db/schema_inspector.py
```

Test SQL safety:

```bash
python backend/utils/sql_safety.py
```

Test query executor:

```bash
python backend/db/query_executor.py
```

Test LLM SQL generation:

```bash
.venv/bin/python -c "from backend.db.schema_inspector import get_database_schema; from backend.agent.sql_agent import generate_sql; print(generate_sql('Show top 5 customers by spending', get_database_schema()))"
```

Test self-healing loop:

```bash
.venv/bin/python -c "from backend.agent.retry_loop import run_self_healing_agent; import pprint; pprint.pp(run_self_healing_agent('Show top 5 customers by spending', 3))"
```

Run automated test suite:

```bash
pytest
```

Or with the virtualenv binary:

```bash
.venv/bin/python -m pytest
```

## Browser URLs

```text
Backend health: http://127.0.0.1:8000/health
Schema:         http://127.0.0.1:8000/schema
Swagger docs:   http://127.0.0.1:8000/docs
Streamlit:      http://localhost:8501
```
