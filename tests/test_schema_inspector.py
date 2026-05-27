from backend.db.schema_inspector import get_database_schema


def test_schema_contains_expected_tables():
    schema = get_database_schema()

    assert set(schema.keys()) == {
        "customers",
        "products",
        "orders",
        "order_items",
        "payments",
    }


def test_customers_schema_contains_expected_columns():
    schema = get_database_schema()
    customer_columns = {column["name"]: column["type"] for column in schema["customers"]["columns"]}

    assert customer_columns["id"] == "INTEGER"
    assert customer_columns["name"] == "TEXT"
    assert customer_columns["email"] == "TEXT"
    assert customer_columns["city"] == "TEXT"
    assert customer_columns["created_at"] == "TEXT"
