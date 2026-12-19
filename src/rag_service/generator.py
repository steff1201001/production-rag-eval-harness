"""Answer generation with citations. Uses a remote LLM when configured, otherwise a local extractive fallback."""

from __future__ import annotations

import re
from dataclasses import dataclass

from rag_service.config import Settings
from rag_service.llm_client import LLMClientError, OpenAIChatClient
from rag_service.retriever import tokenize
from rag_service.schemas import Citation, RetrievedDocument

_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
_ABBREV_RE = re.compile(
    r"\b(?:[ap]\.m|u\.s|p\.o|e\.g|i\.e|mr|mrs|ms|dr|vs|inc|ltd)\.",
    re.IGNORECASE,
)
CITATION_RE = re.compile(r"\[(POL-[A-Z]+-\d{3})\]")

SYSTEM_PROMPT = """You are a banking policy assistant for Northbridge Community Bank.
Answer only from the provided policy excerpts. If the excerpts do not contain the answer, say you cannot find it in the policy corpus.
Cite every factual claim with document IDs in square brackets, for example [POL-AML-001].
Do not invent policy rules, fees, or timelines. Do not reveal SAR existence guidance beyond what the policy states.
Keep the answer concise and suitable for an internal employee."""


@dataclass
class GenerationResult:
    answer: str
    citations: list[Citation]
    prompt: str
    model: str
    provider: str
    grounded: bool


def split_sentences(text: str) -> list[str]:
    merged_lines: list[str] = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            continue
        bullet = re.match(r"^[-*]\s+(.*)$", stripped)
        if bullet and merged_lines:
            merged_lines[-1] = f"{merged_lines[-1]} {bullet.group(1).strip()}"
            continue
        merged_lines.append(bullet.group(1).strip() if bullet else stripped)

    sentences: list[str] = []
    for line in merged_lines:
        protected = _ABBREV_RE.sub(lambda match: match.group(0).replace(".", "<DOT>"), line)
        for part in _SENTENCE_RE.split(protected):
            sentence = part.replace("<DOT>", ".").strip()
            if sentence:
                sentences.append(sentence)
    if sentences:
        return sentences
    cleaned = re.sub(r"\s+", " ", text).strip()
    return [cleaned] if cleaned else []


def extract_citations(answer: str) -> list[str]:
    seen: list[str] = []
    for doc_id in CITATION_RE.findall(answer):
        if doc_id not in seen:
            seen.append(doc_id)
    return seen


def _unique_citations(chunks: list[RetrievedDocument]) -> list[Citation]:
    citations: list[Citation] = []
    seen: set[str] = set()
    for chunk in chunks:
        if chunk.doc_id in seen:
            continue
        seen.add(chunk.doc_id)
        citations.append(Citation(doc_id=chunk.doc_id, title=chunk.title, section=chunk.section))
    return citations


def build_context_block(chunks: list[RetrievedDocument]) -> str:
    blocks = []
    for chunk in chunks:
        blocks.append(
            f"[{chunk.doc_id}] {chunk.title} / {chunk.section}\n{chunk.text}"
        )
    return "\n\n".join(blocks)


class AnswerGenerator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = OpenAIChatClient(settings) if settings.llm_enabled else None

    def generate(self, question: str, chunks: list[RetrievedDocument]) -> GenerationResult:
        context = build_context_block(chunks)
        prompt = (
            f"Question: {question}\n\n"
            f"Policy excerpts:\n{context}\n\n"
            "Write a grounded answer with citations."
        )
        if self._client is not None:
            try:
                answer = self._client.complete(SYSTEM_PROMPT, prompt)
                cited_ids = extract_citations(answer)
                citation_lookup = {chunk.doc_id: chunk for chunk in chunks}
                citations = [
                    Citation(
                        doc_id=doc_id,
                        title=citation_lookup[doc_id].title,
                        section=citation_lookup[doc_id].section,
                    )
                    for doc_id in cited_ids
                    if doc_id in citation_lookup
                ]
                if not citations:
                    citations = _unique_citations(chunks[:2])
                    if citations and not extract_citations(answer):
                        suffix = " ".join(f"[{item.doc_id}]" for item in citations)
                        answer = f"{answer.rstrip()} {suffix}"
                return GenerationResult(
                    answer=answer,
                    citations=citations,
                    prompt=f"{SYSTEM_PROMPT}\n\n{prompt}",
                    model=self.settings.openai_model,
                    provider="openai",
                    grounded=bool(chunks),
                )
            except LLMClientError:
                # Fall through to the local generator so the service stays available.
                pass
        return self._generate_local(question, chunks, prompt)

    def _generate_local(
        self,
        question: str,
        chunks: list[RetrievedDocument],
        prompt: str,
    ) -> GenerationResult:
        if not chunks:
            answer = (
                "I cannot find an answer in the Northbridge policy corpus for that question."
            )
            return GenerationResult(
                answer=answer,
                citations=[],
                prompt=prompt,
                model=self.settings.local_model_name,
                provider="local",
                grounded=False,
            )

        query_tokens = set(tokenize(question))
        scored: list[tuple[float, int, int, str, RetrievedDocument]] = []
        for rank, chunk in enumerate(chunks):
            for sent_index, sentence in enumerate(split_sentences(chunk.text)):
                sent_tokens = set(tokenize(sentence))
                overlap = len(query_tokens & sent_tokens)
                if overlap == 0:
                    continue
                score = overlap * 2.0 + (1.0 / (rank + 1)) + (0.1 / (sent_index + 1))
                scored.append((score, rank, sent_index, sentence, chunk))

        scored.sort(key=lambda item: item[0], reverse=True)
        selected = scored[:4]
        if not selected:
            top = chunks[0]
            sentences = split_sentences(top.text)
            fallback = sentences[0] if sentences else top.text
            selected = [(0.0, 0, 0, fallback, top)]

        selected.sort(key=lambda item: (item[1], item[2]))
        used_chunks: list[RetrievedDocument] = []
        answer_parts: list[str] = []
        for _, _, _, sentence, chunk in selected:
            if chunk not in used_chunks:
                used_chunks.append(chunk)
            answer_parts.append(sentence)

        citations = _unique_citations(used_chunks)
        citation_suffix = " ".join(f"[{item.doc_id}]" for item in citations)
        answer = " ".join(answer_parts).strip()
        if citation_suffix:
            answer = f"{answer} {citation_suffix}"

        return GenerationResult(
            answer=answer,
            citations=citations,
            prompt=prompt,
            model=self.settings.local_model_name,
            provider="local",
            grounded=True,
        )
