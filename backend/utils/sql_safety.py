import re


ALLOWED_STARTING_KEYWORDS = ("SELECT", "WITH")

BLOCKED_KEYWORDS = (
    "DROP",
    "DELETE",
    "UPDATE",
    "INSERT",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "REPLACE",
    "PRAGMA",
    "ATTACH",
    "DETACH",
    "VACUUM",
)


def normalize_sql(sql: str) -> str:
    return sql.strip()


def has_multiple_statements(sql: str) -> bool:
    stripped_sql = sql.strip()

    if not stripped_sql:
        return False

    if stripped_sql.endswith(";"):
        stripped_sql = stripped_sql[:-1]

    return ";" in stripped_sql


def contains_blocked_keyword(sql: str) -> str | None:
    upper_sql = sql.upper()

    for keyword in BLOCKED_KEYWORDS:
        pattern = rf"\b{re.escape(keyword)}\b"
        if re.search(pattern, upper_sql):
            return keyword

    return None


def validate_sql_safety(sql: str) -> tuple[bool, str]:
    cleaned_sql = normalize_sql(sql)

    if not cleaned_sql:
        return False, "Unsafe SQL detected: query is empty"

    if has_multiple_statements(cleaned_sql):
        return False, "Unsafe SQL detected: multiple SQL statements are not allowed"

    upper_sql = cleaned_sql.upper()
    if not upper_sql.startswith(ALLOWED_STARTING_KEYWORDS):
        allowed = ", ".join(ALLOWED_STARTING_KEYWORDS)
        return False, f"Unsafe SQL detected: query must start with {allowed}"

    blocked_keyword = contains_blocked_keyword(cleaned_sql)
    if blocked_keyword:
        return False, f"Unsafe SQL detected: blocked keyword {blocked_keyword}"

    return True, "SQL is safe"


if __name__ == "__main__":
    examples = [
        "SELECT * FROM customers LIMIT 5;",
        "WITH top_customers AS (SELECT * FROM customers) SELECT * FROM top_customers;",
        "DELETE FROM customers;",
        "SELECT * FROM customers; DROP TABLE customers;",
        "PRAGMA table_info(customers);",
        "UPDATE products SET price = 0;",
    ]

    for example in examples:
        is_safe, message = validate_sql_safety(example)
        print(f"SQL: {example}")
        print(f"Safe: {is_safe}")
        print(f"Message: {message}")
        print("-" * 60)
