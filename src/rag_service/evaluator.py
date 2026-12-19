"""Reusable evaluation harness for the banking-policy RAG pipeline."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from statistics import mean
from typing import Any

from rag_service.config import Settings, get_settings
from rag_service.generator import extract_citations
from rag_service.logging_config import configure_logging, log_event
from rag_service.metrics import (
    citation_f1,
    citation_validity,
    precision_at_k,
    recall_at_k,
    summarize_latencies,
    unique_preserve,
)
from rag_service.pipeline import RAGPipeline
from rag_service.reports import utc_now_iso, write_json_report, write_markdown_report

logger = logging.getLogger("rag_service.evaluator")


def load_golden_dataset(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if "items" not in payload or not payload["items"]:
        raise ValueError(f"Golden dataset at {path} has no items")
    return payload


class EvaluationHarness:
    """Score a RAG pipeline against a golden dataset and write reports."""

    def __init__(self, pipeline: RAGPipeline | None = None, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.pipeline = pipeline or RAGPipeline(self.settings)

    def run(self, golden_path: Path | None = None) -> dict[str, Any]:
        dataset = load_golden_dataset(golden_path or self.settings.resolved_golden_path)
        k = int(dataset.get("k", self.settings.top_k))
        item_results: list[dict[str, Any]] = []

        for item in dataset["items"]:
            response = self.pipeline.query(item["question"], top_k=k, request_id=f"eval-{item['id']}")
            retrieved_doc_ids = unique_preserve([doc.doc_id for doc in response.retrieved])
            predicted_citations = extract_citations(response.answer) or [
                citation.doc_id for citation in response.citations
            ]
            judge = self.pipeline.judge.score(item["question"], response.answer, response.retrieved)
            result = {
                "id": item["id"],
                "question": item["question"],
                "answer": response.answer,
                "relevant_doc_ids": item["relevant_doc_ids"],
                "expected_citations": item["expected_citations"],
                "retrieved_doc_ids": retrieved_doc_ids,
                "retrieved_chunk_ids": [doc.chunk_id for doc in response.retrieved],
                "predicted_citations": predicted_citations,
                "retrieval_precision_at_k": round(
                    precision_at_k(retrieved_doc_ids, item["relevant_doc_ids"]), 4
                ),
                "retrieval_recall_at_k": round(
                    recall_at_k(retrieved_doc_ids, item["relevant_doc_ids"]), 4
                ),
                "faithfulness": judge.score,
                "faithfulness_rationale": judge.rationale,
                "citation_accuracy": round(
                    citation_f1(predicted_citations, item["expected_citations"]), 4
                ),
                "citation_validity": round(
                    citation_validity(predicted_citations, retrieved_doc_ids), 4
                ),
                "latency_ms": response.latency_ms,
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "estimated_cost_usd": response.usage.estimated_cost_usd,
                "model": response.usage.model,
                "provider": response.usage.provider,
                "judge_model": judge.model,
                "judge_provider": judge.provider,
            }
            item_results.append(result)
            log_event(
                logger,
                "eval_item_scored",
                event="eval_item_scored",
                item_id=item["id"],
                precision=result["retrieval_precision_at_k"],
                recall=result["retrieval_recall_at_k"],
                faithfulness=result["faithfulness"],
                citation_accuracy=result["citation_accuracy"],
                latency_ms=result["latency_ms"],
            )

        summary = {
            "question_count": len(item_results),
            "retrieval_precision_at_k": round(
                mean(item["retrieval_precision_at_k"] for item in item_results), 4
            ),
            "retrieval_recall_at_k": round(
                mean(item["retrieval_recall_at_k"] for item in item_results), 4
            ),
            "faithfulness": round(mean(item["faithfulness"] for item in item_results), 4),
            "citation_accuracy": round(mean(item["citation_accuracy"] for item in item_results), 4),
            "citation_validity": round(mean(item["citation_validity"] for item in item_results), 4),
            "latency": summarize_latencies([item["latency_ms"] for item in item_results]),
            "mean_estimated_cost_usd": round(
                mean(item["estimated_cost_usd"] for item in item_results), 8
            ),
            "total_estimated_cost_usd": round(
                sum(item["estimated_cost_usd"] for item in item_results), 8
            ),
            "mean_prompt_tokens": round(mean(item["prompt_tokens"] for item in item_results), 2),
            "mean_completion_tokens": round(
                mean(item["completion_tokens"] for item in item_results), 2
            ),
        }
        judge_providers = unique_preserve([item["judge_provider"] for item in item_results])
        payload = {
            "generated_at": utc_now_iso(),
            "dataset": dataset.get("name", "golden"),
            "k": k,
            "generation_model": self.settings.generation_model,
            "judge_model": item_results[0]["judge_model"],
            "judge_provider": ",".join(judge_providers),
            "summary": summary,
            "items": item_results,
        }
        return payload

    def run_and_write(
        self,
        *,
        golden_path: Path | None = None,
        json_path: Path | None = None,
        markdown_path: Path | None = None,
    ) -> dict[str, Any]:
        payload = self.run(golden_path=golden_path)
        reports_dir = self.settings.reports_dir
        json_path = json_path or (reports_dir / "eval_report.json")
        markdown_path = markdown_path or (reports_dir / "eval_report.md")
        write_json_report(json_path, payload)
        write_markdown_report(markdown_path, payload)
        log_event(
            logger,
            "eval_reports_written",
            event="eval_reports_written",
            json_path=str(json_path),
            markdown_path=str(markdown_path),
            summary=payload["summary"],
        )
        return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the banking-policy RAG evaluation harness")
    parser.add_argument("--golden", type=Path, default=None, help="Path to golden dataset JSON")
    parser.add_argument("--json-out", type=Path, default=None, help="JSON report output path")
    parser.add_argument("--md-out", type=Path, default=None, help="Markdown report output path")
    args = parser.parse_args(argv)

    settings = get_settings()
    configure_logging(settings)
    harness = EvaluationHarness(settings=settings)
    payload = harness.run_and_write(
        golden_path=args.golden,
        json_path=args.json_out,
        markdown_path=args.md_out,
    )
    summary = payload["summary"]
    print("Evaluation complete")
    print(f"Questions: {summary['question_count']}")
    print(f"Retrieval precision@{payload['k']}: {summary['retrieval_precision_at_k']:.4f}")
    print(f"Retrieval recall@{payload['k']}: {summary['retrieval_recall_at_k']:.4f}")
    print(f"Faithfulness: {summary['faithfulness']:.4f}")
    print(f"Citation accuracy: {summary['citation_accuracy']:.4f}")
    print(f"Mean latency ms: {summary['latency']['mean_ms']:.3f}")
    print(f"Total estimated cost USD: {summary['total_estimated_cost_usd']:.8f}")
    print(f"JSON report: {args.json_out or settings.reports_dir / 'eval_report.json'}")
    print(f"Markdown report: {args.md_out or settings.reports_dir / 'eval_report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
