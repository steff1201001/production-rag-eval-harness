"""Structured audit logging and PII redaction."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from rag_service.pii import redact_pii


def test_redact_pii_masks_common_identifiers() -> None:
    text = "SSN 123-45-6789 email pat@example.com phone 415-555-0100 account 4111111111111111"
    redacted = redact_pii(text)
    assert "123-45-6789" not in redacted
    assert "pat@example.com" not in redacted
    assert "415-555-0100" not in redacted
    assert "4111111111111111" not in redacted
    assert "[REDACTED_SSN]" in redacted
    assert "[REDACTED_EMAIL]" in redacted


def test_query_writes_redacted_audit_event(client: TestClient, tmp_path: Path, monkeypatch) -> None:
    # The client fixture already points the audit log at tmp_path/audit.jsonl.
    response = client.post(
        "/v1/query",
        json={"question": "Please check SSN 123-45-6789 against the CIP identity rules."},
    )
    assert response.status_code == 200
    audit_path = Path(client.app.state.settings.audit_log_path)
    assert audit_path.exists()
    lines = [line for line in audit_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert lines
    event = json.loads(lines[-1])
    assert event["event"] == "query"
    assert "123-45-6789" not in event["question"]
    assert "[REDACTED_SSN]" in event["question"]
    assert event["retrieved_doc_ids"]
    assert "latency_ms" in event
    assert "model" in event
