"""Load banking policy markdown files and split them into retrievable chunks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_HEADING_RE = re.compile(r"^##\s+(.*)$")
_DOC_ID_RE = re.compile(r"POL-[A-Z]+-\d{3}")


@dataclass(frozen=True)
class PolicyChunk:
    doc_id: str
    chunk_id: str
    title: str
    section: str
    text: str
    source_path: str

    @property
    def indexed_text(self) -> str:
        return f"{self.doc_id} {self.title} {self.section} {self.text}"


@dataclass(frozen=True)
class PolicyDocument:
    doc_id: str
    title: str
    source_path: str
    chunks: tuple[PolicyChunk, ...]


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "section"


def parse_policy_markdown(path: Path) -> PolicyDocument:
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    title = path.stem
    doc_id_match = _DOC_ID_RE.search(path.stem) or _DOC_ID_RE.search(raw)
    doc_id = doc_id_match.group(0) if doc_id_match else path.stem

    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()

    chunks: list[PolicyChunk] = []
    current_section = "Overview"
    buffer: list[str] = []

    def flush() -> None:
        text = "\n".join(buffer).strip()
        if not text:
            return
        chunk_id = f"{doc_id}#{_slug(current_section)}"
        chunks.append(
            PolicyChunk(
                doc_id=doc_id,
                chunk_id=chunk_id,
                title=title,
                section=current_section,
                text=text,
                source_path=str(path),
            )
        )

    for line in lines[1:]:
        heading = _HEADING_RE.match(line)
        if heading:
            flush()
            current_section = heading.group(1).strip()
            buffer = []
            continue
        buffer.append(line)
    flush()

    if not chunks:
        chunks.append(
            PolicyChunk(
                doc_id=doc_id,
                chunk_id=f"{doc_id}#full",
                title=title,
                section="Full document",
                text=raw.strip(),
                source_path=str(path),
            )
        )

    return PolicyDocument(
        doc_id=doc_id,
        title=title,
        source_path=str(path),
        chunks=tuple(chunks),
    )


def load_corpus(policies_dir: Path) -> list[PolicyDocument]:
    if not policies_dir.exists():
        raise FileNotFoundError(f"Policy directory not found: {policies_dir}")
    documents = [
        parse_policy_markdown(path)
        for path in sorted(policies_dir.glob("*.md"))
    ]
    if not documents:
        raise ValueError(f"No policy markdown files found in {policies_dir}")
    return documents


def flatten_chunks(documents: list[PolicyDocument]) -> list[PolicyChunk]:
    return [chunk for document in documents for chunk in document.chunks]
