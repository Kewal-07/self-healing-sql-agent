from pathlib import Path
import sqlite3
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

from backend.db.database import get_connection
from backend.utils.sql_formatter import format_sql
from backend.utils.sql_safety import validate_sql_safety


def execute_sql(sql: str) -> dict:
    formatted_sql = format_sql(sql) or ""
    is_safe, safety_message = validate_sql_safety(formatted_sql)

    if not is_safe:
        return {
            "success": False,
            "columns": [],
            "rows": [],
            "error": safety_message,
        }

    try:
        with get_connection() as connection:
            cursor = connection.execute(formatted_sql)
            columns = [description[0] for description in cursor.description or []]
            rows = [list(row) for row in cursor.fetchall()]

            return {
                "success": True,
                "columns": columns,
                "rows": rows,
                "error": None,
            }

    except sqlite3.Error as error:
        return {
            "success": False,
            "columns": [],
            "rows": [],
            "error": str(error),
        }


if __name__ == "__main__":
    test_queries = [
        "SELECT * FROM customers LIMIT 5;",
        "SELECT customer_name FROM customers;",
    ]

    for query in test_queries:
        print(f"SQL: {query}")
        print(execute_sql(query))
        print("-" * 60)
