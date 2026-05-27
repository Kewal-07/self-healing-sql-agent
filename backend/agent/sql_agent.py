import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from backend.agent.prompts import (
    build_final_answer_prompt,
    build_sql_correction_prompt,
    build_sql_generation_prompt,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def get_openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing. Add it to your .env file.")

    return OpenAI(api_key=api_key)


def extract_json_object(text: str) -> dict[str, Any]:
    cleaned_text = text.strip()

    if cleaned_text.startswith("```"):
        cleaned_text = cleaned_text.strip("`").strip()
        if cleaned_text.startswith("json"):
            cleaned_text = cleaned_text[4:].strip()

    try:
        return json.loads(cleaned_text)
    except json.JSONDecodeError:
        start = cleaned_text.find("{")
        end = cleaned_text.rfind("}")

        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned_text[start : end + 1])

        raise


def parse_json_response(text: str, required_keys: list[str]) -> dict[str, Any]:
    try:
        parsed = extract_json_object(text)
    except json.JSONDecodeError as error:
        return {
            "success": False,
            "error": f"Could not parse LLM JSON response: {error}",
            "raw_response": text,
        }

    missing_keys = [key for key in required_keys if key not in parsed]
    if missing_keys:
        return {
            "success": False,
            "error": f"LLM response missing required keys: {', '.join(missing_keys)}",
            "raw_response": text,
        }

    return {
        "success": True,
        "data": parsed,
    }


def normalize_answer(answer: Any) -> str:
    if isinstance(answer, str):
        return answer

    return json.dumps(answer, indent=2)


def call_llm(prompt: str) -> dict[str, Any]:
    try:
        client = get_openai_client()
        response = client.responses.create(
            model=OPENAI_MODEL,
            input=prompt,
            temperature=0,
        )
        return {
            "success": True,
            "content": response.output_text,
        }
    except Exception as error:
        return {
            "success": False,
            "error": str(error),
        }


def generate_sql(question: str, schema: dict[str, Any]) -> dict[str, Any]:
    prompt = build_sql_generation_prompt(question, schema)
    llm_response = call_llm(prompt)

    if not llm_response["success"]:
        return {
            "success": False,
            "sql": None,
            "explanation": None,
            "error": llm_response["error"],
        }

    parsed_response = parse_json_response(llm_response["content"], ["sql", "explanation"])
    if not parsed_response["success"]:
        return {
            "success": False,
            "sql": None,
            "explanation": None,
            "error": parsed_response["error"],
            "raw_response": parsed_response.get("raw_response"),
        }

    data = parsed_response["data"]
    return {
        "success": True,
        "sql": data["sql"],
        "explanation": data["explanation"],
        "error": None,
    }


def correct_sql(
    question: str,
    schema: dict[str, Any],
    previous_sql: str,
    error_message: str,
    trace: list[dict[str, Any]],
) -> dict[str, Any]:
    prompt = build_sql_correction_prompt(
        question,
        schema,
        previous_sql,
        error_message,
        trace,
    )
    llm_response = call_llm(prompt)

    if not llm_response["success"]:
        return {
            "success": False,
            "sql": None,
            "correction_note": None,
            "error": llm_response["error"],
        }

    parsed_response = parse_json_response(llm_response["content"], ["sql", "correction_note"])
    if not parsed_response["success"]:
        return {
            "success": False,
            "sql": None,
            "correction_note": None,
            "error": parsed_response["error"],
            "raw_response": parsed_response.get("raw_response"),
        }

    data = parsed_response["data"]
    return {
        "success": True,
        "sql": data["sql"],
        "correction_note": data["correction_note"],
        "error": None,
    }


def generate_final_answer(
    question: str,
    final_sql: str,
    columns: list[str],
    rows: list[list[Any]],
) -> dict[str, Any]:
    prompt = build_final_answer_prompt(question, final_sql, columns, rows)
    llm_response = call_llm(prompt)

    if not llm_response["success"]:
        return {
            "success": False,
            "answer": None,
            "error": llm_response["error"],
        }

    parsed_response = parse_json_response(llm_response["content"], ["answer"])
    if not parsed_response["success"]:
        return {
            "success": False,
            "answer": None,
            "error": parsed_response["error"],
            "raw_response": parsed_response.get("raw_response"),
        }

    return {
        "success": True,
        "answer": normalize_answer(parsed_response["data"]["answer"]),
        "error": None,
    }
