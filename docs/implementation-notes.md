# Implementation notes

These notes record the decisions and measurements from building this repository as a standalone portfolio service.

## Goal

The repository had only an MIT license and a stub README. The finished project needed to run on its own: a banking-policy RAG core, a FastAPI service, an evaluation harness, observability, tests, and container packaging.

## Why the corpus is synthetic

A production bank policy set cannot be published here. The 12 markdown policies are fictional Northbridge Community Bank documents. They still use realistic control language: CIP evidence, CTR aggregation, SAR confidentiality, Regulation E dispute windows, Regulation E overdraft opt-in, and retention periods. That makes retrieval and citation scoring meaningful without exposing real customer or bank data.

Each file is chunked on `##` headings. The first evaluation run indexed 12 documents and 96 chunks.

## Why BM25 instead of embeddings

The service has to run in a clean environment with no model download and no API key. An in-memory Okapi BM25 index is deterministic, fast, and easy to test. On the golden set it achieved recall@4 of 1.0000, so every labeled relevant document appeared in the top four chunks. Precision@4 was 0.6562 because BM25 also returned neighboring documents that share terms such as "wire", "fee", "account", or "retained".

A later production iteration could add embeddings or a hybrid retriever. The harness is already separated from the retriever, so that change can be measured against the same golden dataset.

## Generation and judge fallback

`OPENAI_API_KEY` was not present in the build environment. The service therefore used:

- generator: `local-extractive-v1`
- judge: `local-faithfulness-judge-v1`

The extractive generator scores sentences by query-token overlap, keeps the highest-scoring sentences, and cites the source document IDs. Markdown bullet lists are merged into the preceding lead-in sentence so requirements such as photo ID and ITIN stay in the answer. The local judge measures whether answer sentences are supported by retrieved chunk text. If a remote key is configured, both generation and judging switch to the OpenAI-compatible chat API and fall back locally if the remote call fails.

Faithfulness scored 1.0000 on the local run. That is a property of extractive answering, not evidence that a generative model would be perfectly grounded. The README states this limitation next to the numbers.

## Sentence splitting bug found during smoke testing

The first live query for the Fedwire cutoff returned `Domestic Fedwire outgoing wires submitted after 4:30 p.m.` because the sentence splitter treated the period in `p.m.` as a sentence boundary. The splitter now protects abbreviations such as `p.m.`, `a.m.`, `U.S.`, and `P.O.`. Markdown bullets are merged into the preceding sentence so list requirements remain part of the extractive answer. Unit tests cover the `p.m.` and `P.O.` cases. After the fix, the wire-cutoff question returned the full sentence, including `Eastern Time`.

## Metric definitions used in the recorded run

Retrieval metrics are computed on unique document IDs, not raw chunks. A question can retrieve four chunks from one policy and still score precision 1.0 if that policy is relevant.

Citation accuracy is F1 against `expected_citations`. Citation validity is reported separately and scored 1.0000, meaning every cited ID was in the retrieved set. Accuracy was 0.8125 because the generator often cited a supporting second document that the golden label did not require.

Token cost is an estimate. Tokens are approximated from words and punctuation, then priced with GPT-4o-mini-like rates of $0.15 / 1M input tokens and $0.60 / 1M output tokens. The local run estimated $0.00218205 for all 16 questions.

Latency is end-to-end pipeline time inside the process. The recorded local mean was 0.767 ms. That number excludes HTTP overhead and will change on other machines.

## Recorded evaluation run

Command:

```bash
PYTHONPATH=src python -m rag_service.evaluator
```

Results written to `reports/eval_report.json` and `reports/eval_report.md` at `2026-12-19T23:22:51.454999+00:00`:

- questions: 16
- retrieval precision@4: 0.6562
- retrieval recall@4: 1.0000
- faithfulness: 1.0000
- citation accuracy: 0.8125
- citation validity: 1.0000
- mean latency: 0.767 ms
- p50 latency: 0.741 ms
- p95 latency: 1.028 ms
- max latency: 1.093 ms
- mean prompt tokens: 400.94
- mean completion tokens: 127.06
- total estimated cost: $0.00218205

The local run is the source of the published quality metrics.

## Observability

Query handling emits three structured events: `query_received`, `documents_retrieved`, and `query_completed`. The completion event includes latency, model, provider, token counts, estimated cost, and citation IDs. Audit JSONL stores the same operational fields and redacts SSNs, emails, phones, and account-like numbers from the question text.

## Tests

`pytest` covers:

- `/health` readiness and corpus counts
- successful `/v1/query` answers and citations
- validation failures for short, missing, and invalid payloads
- golden dataset loading
- harness report writing
- local judge support scoring
- PII redaction and audit-log writes
- abbreviation-safe sentence splitting

The suite passed with 18 tests after the splitter and bullet-list fixes.

## Container packaging

The Dockerfile uses `python:3.12-slim`, installs `requirements.txt`, copies `src/` and `data/`, and starts Uvicorn. Compose runs the API and an optional `eval` profile. The image built successfully as `production-rag-eval-harness:local`. A container mapped to host port 8001 returned `/health` with `index_ready: true`, 12 documents, and 96 chunks, and answered a wire-cutoff query.

## Regulated-environment limits

This service demonstrates audit logging, PII redaction, request validation, and safe error handling. It does not implement bank-grade identity, authorization, encryption at rest, or immutable log shipping. Those controls are documented in the README as hosting and platform requirements around the application.
