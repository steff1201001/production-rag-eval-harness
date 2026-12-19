"""Evaluation harness, metrics, and report generation."""

from __future__ import annotations

from pathlib import Path

from rag_service.config import Settings
from rag_service.evaluator import EvaluationHarness, load_golden_dataset
from rag_service.generator import split_sentences
from rag_service.judge import FaithfulnessJudge
from rag_service.metrics import citation_f1, precision_at_k, recall_at_k
from rag_service.pipeline import RAGPipeline
from rag_service.schemas import RetrievedDocument


def test_split_sentences_keeps_pm_abbreviation() -> None:
    sentences = split_sentences(
        "Domestic Fedwire outgoing wires submitted after 4:30 p.m. Eastern Time on a business day are processed on the next business day."
    )
    assert len(sentences) == 1
    assert "4:30 p.m. Eastern Time" in sentences[0]


def test_split_sentences_keeps_bullet_requirements() -> None:
    sentences = split_sentences(
        "To open a personal checking account, the applicant must provide:\n"
        "- An unexpired government-issued photo ID\n"
        "- Social Security number or ITIN\n"
    )
    assert len(sentences) == 1
    assert "photo ID" in sentences[0]
    assert "ITIN" in sentences[0]


def test_split_sentences_keeps_po_box_abbreviation() -> None:
    sentences = split_sentences(
        "Residential street address (a P.O. box alone is not sufficient). Date of birth is required."
    )
    assert len(sentences) == 2
    assert "P.O. box alone is not sufficient)." in sentences[0]


def test_metric_helpers() -> None:
    assert precision_at_k(["POL-AML-001", "POL-FEE-001"], ["POL-AML-001"]) == 0.5
    assert recall_at_k(["POL-AML-001", "POL-FEE-001"], ["POL-AML-001", "POL-WIRE-001"]) == 0.5
    assert citation_f1(["POL-AML-001"], ["POL-AML-001"]) == 1.0
    assert citation_f1(["POL-FEE-001"], ["POL-AML-001"]) == 0.0


def test_local_judge_scores_supported_answer() -> None:
    settings = Settings(openai_api_key=None)
    judge = FaithfulnessJudge(settings)
    chunks = [
        RetrievedDocument(
            doc_id="POL-AML-001",
            chunk_id="POL-AML-001#currency-transaction-reports",
            title="POL-AML-001: Anti-Money Laundering Monitoring",
            section="Currency Transaction Reports",
            score=1.0,
            text=(
                "A Currency Transaction Report (CTR) is filed for cash-in or cash-out "
                "transactions that exceed $10,000 in a single business day."
            ),
        )
    ]
    result = judge.score(
        "When is a CTR filed?",
        "A Currency Transaction Report (CTR) is filed for cash-in or cash-out transactions that exceed $10,000 in a single business day. [POL-AML-001]",
        chunks,
    )
    assert result.provider == "local"
    assert result.score >= 0.6


def test_golden_dataset_loads() -> None:
    dataset = load_golden_dataset(Path("data/golden_dataset.json"))
    assert dataset["name"] == "northbridge-banking-policy-golden-v1"
    assert len(dataset["items"]) >= 12


def test_evaluation_harness_writes_reports(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("RAG_AUDIT_LOG_PATH", str(tmp_path / "audit.jsonl"))
    settings = Settings(
        openai_api_key=None,
        audit_log_path=tmp_path / "audit.jsonl",
        reports_dir=tmp_path / "reports",
    )
    pipeline = RAGPipeline(settings)
    harness = EvaluationHarness(pipeline=pipeline, settings=settings)
    json_path = tmp_path / "eval_report.json"
    markdown_path = tmp_path / "eval_report.md"
    payload = harness.run_and_write(json_path=json_path, markdown_path=markdown_path)

    assert json_path.exists()
    assert markdown_path.exists()
    summary = payload["summary"]
    assert summary["question_count"] == 16
    assert 0.0 <= summary["retrieval_precision_at_k"] <= 1.0
    assert 0.0 <= summary["retrieval_recall_at_k"] <= 1.0
    assert 0.0 <= summary["faithfulness"] <= 1.0
    assert 0.0 <= summary["citation_accuracy"] <= 1.0
    assert summary["latency"]["mean_ms"] >= 0
    assert summary["total_estimated_cost_usd"] >= 0
    markdown = markdown_path.read_text(encoding="utf-8")
    assert "Retrieval precision@4" in markdown
    assert "Faithfulness" in markdown
    # Local fallback should retrieve the wire policy for the cutoff question.
    wire_item = next(item for item in payload["items"] if item["id"] == "q04")
    assert "POL-WIRE-001" in wire_item["retrieved_doc_ids"]
    assert wire_item["retrieval_recall_at_k"] == 1.0
