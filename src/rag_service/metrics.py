"""Metric helpers for retrieval, citations, latency, and cost."""

from __future__ import annotations

from statistics import mean


def unique_preserve(values: list[str]) -> list[str]:
    seen: list[str] = []
    for value in values:
        if value not in seen:
            seen.append(value)
    return seen


def precision_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    retrieved = unique_preserve(retrieved_doc_ids)
    if not retrieved:
        return 0.0
    relevant = set(relevant_doc_ids)
    hits = sum(1 for doc_id in retrieved if doc_id in relevant)
    return hits / len(retrieved)


def recall_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    relevant = unique_preserve(relevant_doc_ids)
    if not relevant:
        return 1.0
    retrieved = set(retrieved_doc_ids)
    hits = sum(1 for doc_id in relevant if doc_id in retrieved)
    return hits / len(relevant)


def citation_f1(predicted: list[str], expected: list[str]) -> float:
    pred = set(predicted)
    exp = set(expected)
    if not pred and not exp:
        return 1.0
    if not pred or not exp:
        return 0.0
    true_positive = len(pred & exp)
    precision = true_positive / len(pred)
    recall = true_positive / len(exp)
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def citation_validity(predicted: list[str], retrieved_doc_ids: list[str]) -> float:
    if not predicted:
        return 0.0
    retrieved = set(retrieved_doc_ids)
    valid = sum(1 for doc_id in predicted if doc_id in retrieved)
    return valid / len(predicted)


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (len(ordered) - 1) * pct
    low = int(rank)
    high = min(low + 1, len(ordered) - 1)
    weight = rank - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def summarize_latencies(values: list[float]) -> dict[str, float]:
    if not values:
        return {"mean_ms": 0.0, "p50_ms": 0.0, "p95_ms": 0.0, "max_ms": 0.0}
    return {
        "mean_ms": round(mean(values), 3),
        "p50_ms": round(percentile(values, 0.50), 3),
        "p95_ms": round(percentile(values, 0.95), 3),
        "max_ms": round(max(values), 3),
    }
