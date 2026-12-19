"""Query API validation, retrieval, citations, and error handling."""

from fastapi.testclient import TestClient


def test_query_returns_grounded_answer_with_citations(client: TestClient) -> None:
    response = client.post(
        "/v1/query",
        json={"question": "What is the cutoff time for domestic Fedwire outgoing wires?"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["grounded"] is True
    assert payload["retrieved"]
    assert payload["citations"]
    assert "4:30 p.m. Eastern Time" in payload["answer"]
    assert any(item["doc_id"] == "POL-WIRE-001" for item in payload["retrieved"])
    assert payload["usage"]["total_tokens"] > 0
    assert payload["latency_ms"] >= 0
    assert payload["request_id"]


def test_query_checking_account_includes_required_documents(client: TestClient) -> None:
    response = client.post(
        "/v1/query",
        json={"question": "What documents are required to open a personal checking account?"},
    )
    assert response.status_code == 200
    answer = response.json()["answer"]
    assert "photo ID" in answer
    assert "ITIN" in answer


def test_query_rejects_short_question(client: TestClient) -> None:
    response = client.post("/v1/query", json={"question": "hi"})
    assert response.status_code == 422
    payload = response.json()
    assert payload["error"] == "validation_error"
    assert payload["request_id"]


def test_query_rejects_missing_question(client: TestClient) -> None:
    response = client.post("/v1/query", json={"top_k": 3})
    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"


def test_query_rejects_invalid_top_k(client: TestClient) -> None:
    response = client.post(
        "/v1/query",
        json={"question": "What documents are required to open a personal checking account?", "top_k": 99},
    )
    assert response.status_code == 422


def test_query_honors_top_k(client: TestClient) -> None:
    response = client.post(
        "/v1/query",
        json={
            "question": "How long must CIP records be retained after an account is closed?",
            "top_k": 2,
        },
    )
    assert response.status_code == 200
    assert len(response.json()["retrieved"]) <= 2


def test_pii_in_question_does_not_break_query(client: TestClient) -> None:
    response = client.post(
        "/v1/query",
        json={
            "question": "Customer SSN 123-45-6789 asked when a Currency Transaction Report is filed."
        },
    )
    assert response.status_code == 200
    assert response.json()["retrieved"]
