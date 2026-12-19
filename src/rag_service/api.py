"""FastAPI application for the banking-policy RAG service."""

from __future__ import annotations

import logging
import uuid
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from rag_service.config import get_settings
from rag_service.logging_config import configure_logging, log_event
from rag_service.pipeline import RAGPipeline
from rag_service.schemas import ErrorResponse, HealthResponse, QueryRequest, QueryResponse

logger = logging.getLogger("rag_service.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings)
    app.state.settings = settings
    app.state.pipeline = RAGPipeline(settings)
    log_event(
        logger,
        "service_started",
        event="service_started",
        document_count=app.state.pipeline.document_count,
        chunk_count=app.state.pipeline.chunk_count,
        generation_model=settings.generation_model,
        llm_enabled=settings.llm_enabled,
    )
    yield


app = FastAPI(
    title="Northbridge Policy RAG",
    description="Containerized banking-policy RAG service with evaluation and observability.",
    version="1.0.0",
    lifespan=lifespan,
)


def _request_id(request: Request) -> str:
    return getattr(request.state, "request_id", str(uuid.uuid4()))


@app.middleware("http")
async def attach_request_id(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    request_id = _request_id(request)
    log_event(
        logger,
        "request_validation_failed",
        event="request_validation_failed",
        request_id=request_id,
        errors=exc.errors(),
    )
    payload = ErrorResponse(
        error="validation_error",
        detail="Request failed validation.",
        request_id=request_id,
    )
    return JSONResponse(status_code=422, content=payload.model_dump())


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    request_id = _request_id(request)
    payload = ErrorResponse(
        error="http_error",
        detail=str(exc.detail),
        request_id=request_id,
    )
    return JSONResponse(status_code=exc.status_code, content=payload.model_dump())


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    request_id = _request_id(request)
    logger.exception(
        "unhandled_error",
        extra={"event_data": {"event": "unhandled_error", "request_id": request_id}},
    )
    payload = ErrorResponse(
        error="internal_error",
        detail="An unexpected error occurred.",
        request_id=request_id,
    )
    return JSONResponse(status_code=500, content=payload.model_dump())


@app.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    pipeline: RAGPipeline | None = getattr(request.app.state, "pipeline", None)
    settings = getattr(request.app.state, "settings", get_settings())
    ready = pipeline is not None and pipeline.chunk_count > 0
    return HealthResponse(
        status="ok" if ready else "degraded",
        index_ready=ready,
        document_count=pipeline.document_count if pipeline else 0,
        chunk_count=pipeline.chunk_count if pipeline else 0,
        generation_model=settings.generation_model,
        judge_model=settings.active_judge_model,
        llm_enabled=settings.llm_enabled,
        version=settings.app_version,
    )


@app.post("/v1/query", response_model=QueryResponse)
async def query(payload: QueryRequest, request: Request) -> QueryResponse:
    pipeline: RAGPipeline = request.app.state.pipeline
    settings = request.app.state.settings
    if len(payload.question) > settings.max_question_chars:
        raise HTTPException(status_code=400, detail="Question exceeds maximum length.")
    try:
        return pipeline.query(
            payload.question,
            top_k=payload.top_k,
            request_id=_request_id(request),
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception(
            "query_failed",
            extra={
                "event_data": {
                    "event": "query_failed",
                    "request_id": _request_id(request),
                }
            },
        )
        raise HTTPException(status_code=500, detail="Query processing failed.") from exc


@app.get("/")
async def root() -> dict[str, Any]:
    return {
        "service": "Northbridge Policy RAG",
        "health": "/health",
        "query": "/v1/query",
    }
