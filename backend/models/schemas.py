from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AskRequest(BaseModel):
    question: str
    max_retries: int = 3


class TraceItem(BaseModel):
    attempt: int
    generated_sql: str
    status: str
    error_message: str | None = None
    explanation: str | None = None
    correction_note: str | None = None


class AskResponse(BaseModel):
    question: str
    final_answer: str
    final_sql: str | None
    columns: list[str]
    rows: list[list[Any]]
    success: bool
    attempts_used: int
    trace: list[TraceItem]


class SchemaResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    database_schema: dict[str, Any] = Field(alias="schema")


class QueryResult(BaseModel):
    success: bool
    columns: list[str]
    rows: list[list[Any]]
    error: str | None = None
