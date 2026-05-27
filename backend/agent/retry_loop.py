from typing import Any

from backend.agent.sql_agent import correct_sql, generate_final_answer, generate_sql
from backend.db.query_executor import execute_sql
from backend.db.schema_inspector import get_database_schema
from backend.utils.sql_formatter import format_sql


def build_failure_response(
    question: str,
    final_sql: str | None,
    attempts_used: int,
    trace: list[dict[str, Any]],
    error_message: str,
) -> dict[str, Any]:
    return {
        "question": question,
        "final_answer": error_message,
        "final_sql": final_sql,
        "columns": [],
        "rows": [],
        "success": False,
        "attempts_used": attempts_used,
        "trace": trace,
    }


def run_self_healing_agent(question: str, max_retries: int = 3) -> dict[str, Any]:
    schema = get_database_schema()
    trace = []
    attempts_allowed = max(1, max_retries)

    generation_result = generate_sql(question, schema)
    if not generation_result["success"]:
        trace.append(
            {
                "attempt": 1,
                "generated_sql": "",
                "status": "llm_error",
                "error_message": generation_result["error"],
                "explanation": None,
                "correction_note": None,
            }
        )
        return build_failure_response(
            question,
            None,
            1,
            trace,
            "Failed to generate SQL.",
        )

    current_sql = format_sql(generation_result["sql"])
    current_explanation = generation_result["explanation"]
    current_correction_note = None

    for attempt in range(1, attempts_allowed + 1):
        execution_result = execute_sql(current_sql)

        if execution_result["success"]:
            trace.append(
                {
                    "attempt": attempt,
                    "generated_sql": format_sql(current_sql) or "",
                    "status": "success",
                    "error_message": None,
                    "explanation": current_explanation,
                    "correction_note": current_correction_note,
                }
            )

            final_answer_result = generate_final_answer(
                question,
                current_sql,
                execution_result["columns"],
                execution_result["rows"],
            )

            if not final_answer_result["success"]:
                return build_failure_response(
                    question,
                    current_sql,
                    attempt,
                    trace,
                    f"SQL executed, but final answer generation failed: {final_answer_result['error']}",
                )

            return {
                "question": question,
                "final_answer": final_answer_result["answer"],
                "final_sql": current_sql,
                "columns": execution_result["columns"],
                "rows": execution_result["rows"],
                "success": True,
                "attempts_used": attempt,
                "trace": trace,
            }

        trace.append(
            {
            "attempt": attempt,
            "generated_sql": format_sql(current_sql) or "",
                "status": "failed",
                "error_message": execution_result["error"],
                "explanation": current_explanation,
                "correction_note": current_correction_note,
            }
        )

        if attempt == attempts_allowed:
            return build_failure_response(
                question,
                current_sql,
                attempt,
                trace,
                f"Query failed after {attempts_allowed} attempt(s): {execution_result['error']}",
            )

        correction_result = correct_sql(
            question,
            schema,
            current_sql,
            execution_result["error"],
            trace,
        )

        if not correction_result["success"]:
            return build_failure_response(
                question,
                current_sql,
                attempt,
                trace,
                f"SQL correction failed: {correction_result['error']}",
            )

        current_sql = format_sql(correction_result["sql"])
        current_explanation = None
        current_correction_note = correction_result["correction_note"]

    return build_failure_response(
        question,
        current_sql,
        attempts_allowed,
        trace,
        "Query failed unexpectedly.",
    )
