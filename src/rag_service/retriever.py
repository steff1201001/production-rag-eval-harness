"""In-memory BM25 retriever over policy chunks."""

from __future__ import annotations

import math
import re
from collections import Counter

from rag_service.corpus import PolicyChunk
from rag_service.schemas import RetrievedDocument

_TOKEN_RE = re.compile(r"[a-z0-9$]+(?:\.[0-9]+)?", re.IGNORECASE)
_STOPWORDS = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "of",
    "to",
    "for",
    "in",
    "on",
    "at",
    "by",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "this",
    "that",
    "these",
    "those",
    "with",
    "as",
    "from",
    "it",
    "its",
    "if",
    "when",
    "what",
    "which",
    "who",
    "whom",
    "how",
    "do",
    "does",
    "did",
    "can",
    "may",
    "must",
    "should",
    "shall",
    "will",
    "would",
    "about",
    "into",
    "than",
    "then",
    "so",
    "such",
    "not",
    "no",
    "nor",
    "too",
    "very",
    "any",
    "all",
    "each",
    "per",
}


def tokenize(text: str) -> list[str]:
    return [
        token.lower()
        for token in _TOKEN_RE.findall(text)
        if token.lower() not in _STOPWORDS and len(token) > 1
    ]


class BM25Retriever:
    """Okapi BM25 over policy chunks. Deterministic and fully local."""

    def __init__(self, chunks: list[PolicyChunk], *, k1: float = 1.5, b: float = 0.75) -> None:
        if not chunks:
            raise ValueError("Retriever requires at least one chunk")
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(chunk.indexed_text) for chunk in chunks]
        self.doc_len = [len(tokens) or 1 for tokens in self.doc_tokens]
        self.avgdl = sum(self.doc_len) / len(self.doc_len)
        self.doc_freq: Counter[str] = Counter()
        self.term_freqs: list[Counter[str]] = []
        for tokens in self.doc_tokens:
            counts = Counter(tokens)
            self.term_freqs.append(counts)
            self.doc_freq.update(counts.keys())
        self.n_docs = len(chunks)

    def _idf(self, term: str) -> float:
        df = self.doc_freq.get(term, 0)
        return math.log(1 + (self.n_docs - df + 0.5) / (df + 0.5))

    def score(self, query: str, index: int) -> float:
        query_tokens = tokenize(query)
        if not query_tokens:
            return 0.0
        counts = self.term_freqs[index]
        dl = self.doc_len[index]
        score = 0.0
        for term in query_tokens:
            freq = counts.get(term, 0)
            if freq == 0:
                continue
            idf = self._idf(term)
            denom = freq + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
            score += idf * (freq * (self.k1 + 1) / denom)
        return score

    def retrieve(self, query: str, top_k: int = 4) -> list[RetrievedDocument]:
        ranked = sorted(
            (
                (self.score(query, index), index)
                for index in range(self.n_docs)
            ),
            key=lambda item: item[0],
            reverse=True,
        )
        results: list[RetrievedDocument] = []
        for score, index in ranked[:top_k]:
            if score <= 0:
                continue
            chunk = self.chunks[index]
            results.append(
                RetrievedDocument(
                    doc_id=chunk.doc_id,
                    chunk_id=chunk.chunk_id,
                    title=chunk.title,
                    section=chunk.section,
                    score=round(score, 4),
                    text=chunk.text,
                )
            )
        return results
