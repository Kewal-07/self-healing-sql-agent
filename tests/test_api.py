from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_schema_endpoint():
    response = client.get("/schema")

    assert response.status_code == 200
    assert "customers" in response.json()["schema"]


def test_execute_test_endpoint_blocks_unsafe_sql():
    response = client.post(
        "/execute-test",
        content="DELETE FROM customers;",
        headers={"content-type": "text/plain"},
    )

    assert response.status_code == 200
    assert response.json()["success"] is False
    assert "Unsafe SQL detected" in response.json()["error"]


def test_ask_endpoint_with_mocked_agent(monkeypatch):
    def fake_run_self_healing_agent(question: str, max_retries: int = 3):
        return {
            "question": question,
            "final_answer": "Aarav Sharma is the first customer in the sample data.",
            "final_sql": "SELECT id, name\nFROM customers\nLIMIT 1",
            "columns": ["id", "name"],
            "rows": [[1, "Aarav Sharma"]],
            "success": True,
            "attempts_used": 1,
            "trace": [
                {
                    "attempt": 1,
                    "generated_sql": "SELECT id, name\nFROM customers\nLIMIT 1",
                    "status": "success",
                    "error_message": None,
                    "explanation": "Test explanation.",
                    "correction_note": None,
                }
            ],
        }

    monkeypatch.setattr("backend.main.run_self_healing_agent", fake_run_self_healing_agent)

    response = client.post(
        "/ask",
        json={"question": "Who is the first customer?", "max_retries": 3},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["final_answer"] == "Aarav Sharma is the first customer in the sample data."
    assert body["trace"][0]["status"] == "success"
