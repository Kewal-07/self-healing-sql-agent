from backend.utils.sql_formatter import format_sql


def test_format_sql_adds_line_breaks_before_major_clauses():
    sql = "SELECT c.name, SUM(o.total_amount) FROM customers c JOIN orders o ON c.id = o.customer_id GROUP BY c.name ORDER BY SUM(o.total_amount) DESC LIMIT 5"

    formatted = format_sql(sql)

    assert "\nFROM customers" in formatted
    assert "\nJOIN orders" in formatted
    assert "\nGROUP BY c.name" in formatted
    assert "\nORDER BY SUM" in formatted
    assert "\nLIMIT 5" in formatted
