"""End-to-end retrieve-then-generate pipeline with observability hooks."""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass

from rag_service.config import Settings, get_settings
from rag_service.corpus import flatten_chunks, load_corpus
from rag_service.generator import AnswerGenerator
from rag_service.judge import FaithfulnessJudge
from rag_service.logging_config import AuditLogger, log_event
from rag_service.pii import redact_pii
from rag_service.retriever import BM25Retriever
from rag_service.schemas import QueryResponse, RetrievedDocument
from rag_service.tokens import build_usage

logger = logging.getLogger("rag_service.pipeline")


@dataclass
class PipelineResult:
    response: QueryResponse
    retrieved: list[RetrievedDocument]


class RAGPipeline:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        documents = load_corpus(self.settings.resolved_policies_dir)
        self.documents = documents
        self.chunks = flatten_chunks(documents)
        self.retriever = BM25Retriever(self.chunks)
        self.generator = AnswerGenerator(self.settings)
        self.judge = FaithfulnessJudge(self.settings)
        self.audit = AuditLogger(self.settings.audit_log_path)
        self.document_count = len(documents)
        self.chunk_count = len(self.chunks)

    def query(
        self,
        question: str,
        *,
        top_k: int | None = None,
        request_id: str | None = None,
    ) -> QueryResponse:
        request_id = request_id or str(uuid.uuid4())
        k = top_k or self.settings.top_k
        started = time.perf_counter()
        redacted_question = redact_pii(question)

        log_event(
            logger,
            "query_received",
            event="query_received",
            request_id=request_id,
            question=redacted_question,
            top_k=k,
        )

        retrieved = self.retriever.retrieve(question, top_k=k)
        log_event(
            logger,
            "documents_retrieved",
            event="documents_retrieved",
            request_id=request_id,
            retrieved_doc_ids=[item.doc_id for item in retrieved],
            retrieved_chunk_ids=[item.chunk_id for item in retrieved],
            scores=[item.score for item in retrieved],
        )

        generation = self.generator.generate(question, retrieved)
        usage = build_usage(
            generation.prompt,
            generation.answer,
            self.settings,
            model=generation.model,
            provider=generation.provider,
        )
        latency_ms = round((time.perf_counter() - started) * 1000, 3)

        log_event(
            logger,
            "query_completed",
            event="query_completed",
            request_id=request_id,
            latency_ms=latency_ms,
            model=usage.model,
            provider=usage.provider,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            estimated_cost_usd=usage.estimated_cost_usd,
            citation_ids=[item.doc_id for item in generation.citations],
            grounded=generation.grounded,
        )

        self.audit.write(
            {
                "event": "query",
                "request_id": request_id,
                "question": question,
                "retrieved_doc_ids": [item.doc_id for item in retrieved],
                "citation_ids": [item.doc_id for item in generation.citations],
                "latency_ms": latency_ms,
                "model": usage.model,
                "provider": usage.provider,
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "estimated_cost_usd": usage.estimated_cost_usd,
            }
        )

        return QueryResponse(
            request_id=request_id,
            question=question,
            answer=generation.answer,
            citations=generation.citations,
            retrieved=retrieved,
            latency_ms=latency_ms,
            usage=usage,
            grounded=generation.grounded,
        )
