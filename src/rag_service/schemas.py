"""Pydantic request and response models for the HTTP API."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=10)

    @field_validator("question")
    @classmethod
    def strip_question(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("question must contain at least 3 non-whitespace characters")
        return cleaned


class RetrievedDocument(BaseModel):
    doc_id: str
    chunk_id: str
    title: str
    section: str
    score: float
    text: str


class Citation(BaseModel):
    doc_id: str
    title: str
    section: str


class TokenUsage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost_usd: float
    model: str
    provider: str


class QueryResponse(BaseModel):
    request_id: str
    question: str
    answer: str
    citations: list[Citation]
    retrieved: list[RetrievedDocument]
    latency_ms: float
    usage: TokenUsage
    grounded: bool


class HealthResponse(BaseModel):
    status: str
    index_ready: bool
    document_count: int
    chunk_count: int
    generation_model: str
    judge_model: str
    llm_enabled: bool
    version: str


class ErrorResponse(BaseModel):
    error: str
    detail: str
    request_id: str | None = None
