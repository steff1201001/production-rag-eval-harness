"""Write JSON and human-readable evaluation reports."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def write_json_report(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def render_markdown_report(payload: dict[str, Any]) -> str:
    summary = payload["summary"]
    lines = [
        "# RAG Evaluation Report",
        "",
        f"- Generated at: {payload['generated_at']}",
        f"- Dataset: {payload['dataset']}",
        f"- Questions: {summary['question_count']}",
        f"- Generation model: {payload['generation_model']}",
        f"- Judge model: {payload['judge_model']}",
        f"- Judge provider: {payload['judge_provider']}",
        "",
        "## Aggregate metrics",
        "",
        f"- Retrieval precision@{payload['k']}: {summary['retrieval_precision_at_k']:.4f}",
        f"- Retrieval recall@{payload['k']}: {summary['retrieval_recall_at_k']:.4f}",
        f"- Faithfulness (LLM-as-judge / local fallback): {summary['faithfulness']:.4f}",
        f"- Citation accuracy (F1 vs golden citations): {summary['citation_accuracy']:.4f}",
        f"- Citation validity (cited IDs present in retrieved docs): {summary['citation_validity']:.4f}",
        f"- Mean latency: {summary['latency']['mean_ms']:.3f} ms",
        f"- p50 latency: {summary['latency']['p50_ms']:.3f} ms",
        f"- p95 latency: {summary['latency']['p95_ms']:.3f} ms",
        f"- Mean estimated cost: ${summary['mean_estimated_cost_usd']:.8f}",
        f"- Total estimated cost: ${summary['total_estimated_cost_usd']:.8f}",
        f"- Mean prompt tokens: {summary['mean_prompt_tokens']:.2f}",
        f"- Mean completion tokens: {summary['mean_completion_tokens']:.2f}",
        "",
        "## Per-question results",
        "",
    ]
    for item in payload["items"]:
        lines.extend(
            [
                f"### {item['id']}: {item['question']}",
                "",
                f"- Retrieved: {', '.join(item['retrieved_doc_ids']) or '(none)'}",
                f"- Relevant: {', '.join(item['relevant_doc_ids'])}",
                f"- Citations: {', '.join(item['predicted_citations']) or '(none)'}",
                f"- Expected citations: {', '.join(item['expected_citations'])}",
                f"- Precision@{payload['k']}: {item['retrieval_precision_at_k']:.4f}",
                f"- Recall@{payload['k']}: {item['retrieval_recall_at_k']:.4f}",
                f"- Faithfulness: {item['faithfulness']:.4f}",
                f"- Citation accuracy: {item['citation_accuracy']:.4f}",
                f"- Latency: {item['latency_ms']:.3f} ms",
                f"- Estimated cost: ${item['estimated_cost_usd']:.8f}",
                f"- Judge rationale: {item['faithfulness_rationale']}",
                f"- Answer: {item['answer']}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def write_markdown_report(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown_report(payload), encoding="utf-8")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
