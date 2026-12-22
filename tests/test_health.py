"""Health endpoint checks."""

from fastapi.testclient import TestClient


def test_health_reports_ready_index(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["index_ready"] is True
    assert payload["document_count"] == 12
    assert payload["chunk_count"] > 12
    assert payload["llm_enabled"] is False
    assert payload["generation_model"] == "local-extractive-v1"
    assert "x-request-id" in response.headers


def test_root_lists_endpoints(client: TestClient) -> None:
    response = client.get("/v1")
    assert response.status_code == 200
    payload = response.json()
    assert payload["health"] == "/health"
    assert payload["query"] == "/v1/query"


def test_console_ui_and_examples(client: TestClient) -> None:
    ui = client.get("/")
    assert ui.status_code == 200
    assert "Evaluation Harness" in ui.text
    examples = client.get("/v1/examples")
    assert examples.status_code == 200
    assert len(examples.json()["items"]) == 16
