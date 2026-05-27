from backend.utils.sql_safety import validate_sql_safety


def test_select_query_is_safe():
    is_safe, message = validate_sql_safety("SELECT * FROM customers LIMIT 5;")

    assert is_safe is True
    assert message == "SQL is safe"


def test_with_query_is_safe():
    is_safe, message = validate_sql_safety(
        "WITH totals AS (SELECT customer_id FROM orders) SELECT * FROM totals;"
    )

    assert is_safe is True
    assert message == "SQL is safe"


def test_update_query_is_blocked():
    is_safe, message = validate_sql_safety("UPDATE products SET price = 0;")

    assert is_safe is False
    assert "Unsafe SQL detected" in message


def test_multiple_statements_are_blocked():
    is_safe, message = validate_sql_safety("SELECT * FROM customers; DROP TABLE customers;")

    assert is_safe is False
    assert "multiple SQL statements" in message
