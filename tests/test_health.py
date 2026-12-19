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
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["health"] == "/health"
    assert payload["query"] == "/v1/query"
