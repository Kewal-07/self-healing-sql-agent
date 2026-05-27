from pathlib import Path
import pprint
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

from backend.db.database import get_connection


def quote_identifier(identifier: str) -> str:
    escaped_identifier = identifier.replace('"', '""')
    return f'"{escaped_identifier}"'


def get_table_names() -> list[str]:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        )
        return [row["name"] for row in cursor.fetchall()]


def get_columns_for_table(table_name: str) -> list[dict[str, str]]:
    with get_connection() as connection:
        cursor = connection.execute(f"PRAGMA table_info({quote_identifier(table_name)})")
        columns = []

        for row in cursor.fetchall():
            columns.append(
                {
                    "name": row["name"],
                    "type": row["type"],
                }
            )

        return columns


def get_database_schema() -> dict[str, dict[str, list[dict[str, str]]]]:
    schema = {}

    for table_name in get_table_names():
        schema[table_name] = {
            "columns": get_columns_for_table(table_name),
        }

    return schema


if __name__ == "__main__":
    pprint.pp(get_database_schema())
