from fastapi import Body, FastAPI

from backend.agent.retry_loop import run_self_healing_agent
from backend.db.query_executor import execute_sql
from backend.db.schema_inspector import get_database_schema
from backend.models.schemas import AskRequest, AskResponse, QueryResult, SchemaResponse


app = FastAPI(title="Self-Healing SQL Agent")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/schema", response_model=SchemaResponse)
def read_schema() -> dict:
    return {"schema": get_database_schema()}


@app.post("/execute-test", response_model=QueryResult)
def execute_test_sql(sql: str = Body(..., media_type="text/plain")) -> dict:
    return execute_sql(sql)


@app.post("/ask", response_model=AskResponse)
def ask_database(request: AskRequest) -> dict:
    return run_self_healing_agent(request.question, request.max_retries)
