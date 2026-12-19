"""Faithfulness scoring with an LLM-as-judge path and a deterministic local fallback."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from rag_service.config import Settings
from rag_service.generator import CITATION_RE, split_sentences
from rag_service.llm_client import LLMClientError, OpenAIChatClient
from rag_service.retriever import tokenize
from rag_service.schemas import RetrievedDocument

JUDGE_SYSTEM_PROMPT = """You are an evaluation judge for a banking policy RAG system.
Score whether the answer is faithful to the retrieved policy excerpts.
Return JSON only with keys: score (float 0 to 1), rationale (string).
A score of 1 means every factual claim is supported by the excerpts.
A score of 0 means the answer is unsupported or contradicts the excerpts.
Do not reward fluent wording that is not grounded in the excerpts."""


@dataclass
class JudgeResult:
    score: float
    rationale: str
    model: str
    provider: str


def _strip_citations(answer: str) -> str:
    return CITATION_RE.sub("", answer).strip()


class FaithfulnessJudge:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = OpenAIChatClient(settings) if settings.llm_enabled else None

    def score(self, question: str, answer: str, chunks: list[RetrievedDocument]) -> JudgeResult:
        if self._client is not None:
            try:
                return self._score_llm(question, answer, chunks)
            except (LLMClientError, ValueError, json.JSONDecodeError, KeyError, TypeError):
                pass
        return self._score_local(answer, chunks)

    def _score_llm(
        self,
        question: str,
        answer: str,
        chunks: list[RetrievedDocument],
    ) -> JudgeResult:
        context = "\n\n".join(
            f"[{chunk.doc_id}] {chunk.section}: {chunk.text}" for chunk in chunks
        )
        user_prompt = (
            f"Question: {question}\n\n"
            f"Answer: {answer}\n\n"
            f"Retrieved excerpts:\n{context}\n\n"
            "Return JSON only."
        )
        raw = self._client.complete(JUDGE_SYSTEM_PROMPT, user_prompt)  # type: ignore[union-attr]
        match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
        payload = json.loads(match.group(0) if match else raw)
        score = float(payload["score"])
        score = min(1.0, max(0.0, score))
        rationale = str(payload.get("rationale", "LLM judge score"))
        return JudgeResult(
            score=round(score, 4),
            rationale=rationale,
            model=self.settings.openai_model,
            provider="openai",
        )

    def _score_local(self, answer: str, chunks: list[RetrievedDocument]) -> JudgeResult:
        if not chunks:
            unsupported = "cannot find" not in answer.lower()
            return JudgeResult(
                score=0.0 if unsupported else 1.0,
                rationale="No retrieved context was available for grounding.",
                model=self.settings.judge_model_name,
                provider="local",
            )

        context_tokens = set()
        for chunk in chunks:
            context_tokens.update(tokenize(chunk.text))
            context_tokens.update(tokenize(chunk.title))
            context_tokens.update(tokenize(chunk.section))

        sentences = split_sentences(_strip_citations(answer))
        if not sentences:
            return JudgeResult(
                score=0.0,
                rationale="Answer contained no evaluable sentences.",
                model=self.settings.judge_model_name,
                provider="local",
            )

        supported = 0
        details: list[str] = []
        for sentence in sentences:
            tokens = tokenize(sentence)
            if not tokens:
                supported += 1
                continue
            overlap = sum(1 for token in tokens if token in context_tokens) / len(tokens)
            if overlap >= 0.6:
                supported += 1
            else:
                details.append(f"low support ({overlap:.2f}): {sentence}")

        score = supported / len(sentences)
        rationale = (
            f"{supported}/{len(sentences)} answer sentences were supported by retrieved policy text."
        )
        if details:
            rationale += " " + " ".join(details[:3])
        return JudgeResult(
            score=round(score, 4),
            rationale=rationale,
            model=self.settings.judge_model_name,
            provider="local",
        )
