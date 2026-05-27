from backend.db.query_executor import execute_sql


def test_execute_sql_returns_rows_for_safe_query():
    result = execute_sql("SELECT id, name FROM customers ORDER BY id LIMIT 2;")

    assert result["success"] is True
    assert result["columns"] == ["id", "name"]
    assert result["rows"] == [[1, "Aarav Sharma"], [2, "Ananya Iyer"]]
    assert result["error"] is None


def test_execute_sql_returns_database_error_for_bad_column():
    result = execute_sql("SELECT customer_name FROM customers;")

    assert result["success"] is False
    assert result["columns"] == []
    assert result["rows"] == []
    assert "no such column" in result["error"]


def test_execute_sql_blocks_unsafe_query():
    result = execute_sql("DROP TABLE customers;")

    assert result["success"] is False
    assert result["columns"] == []
    assert result["rows"] == []
    assert "Unsafe SQL detected" in result["error"]
