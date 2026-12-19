"""Shared fixtures for API and evaluation tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from rag_service.config import reset_settings_cache


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("RAG_AUDIT_LOG_PATH", str(tmp_path / "audit.jsonl"))
    monkeypatch.setenv("RAG_REPORTS_DIR", str(tmp_path / "reports"))
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("RAG_OPENAI_API_KEY", raising=False)
    reset_settings_cache()
    from rag_service.api import app

    with TestClient(app) as test_client:
        yield test_client
    reset_settings_cache()
