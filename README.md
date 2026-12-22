# Productionized RAG Service with Evaluation Harness & Observability

FastAPI, Docker, Evaluation Frameworks, Observability, LLM-as-Judge Metrics

A self-contained banking-policy RAG service for a fictional institution, Northbridge Community Bank. The repository includes the policy corpus, retrieval and generation pipeline, FastAPI service, evaluation harness, structured logging, tests, and container packaging so the project runs without an external vector database or a required LLM API key.

## Resume highlights

- Productionized the banking policy RAG system into a containerized FastAPI service with request validation, error handling, configuration management, and a health endpoint.
- Developed a reusable evaluation harness with a golden dataset that scores retrieval precision/recall, faithfulness (LLM-as-judge), citation accuracy, latency, and estimated token cost, generating both JSON and human-readable reports.
- Added structured logging and basic observability for queries, retrieved documents, latency, and model usage to support debugging and quality monitoring.
- Documented architecture decisions, evaluation methodology, and regulated-environment considerations (audit logging, PII handling, security) in a comprehensive README.

## What this repository contains

- `src/rag_service/`: FastAPI app, BM25 retriever, answer generator, faithfulness judge, evaluation harness, metrics, and logging
- `data/policies/`: 12 synthetic internal banking policies covering KYC, AML, wires, accounts, cards, loans, privacy, complaints, fees, overdrafts, security, and retention
- `data/golden_dataset.json`: 16 labeled questions with relevant document IDs and expected citations
- `tests/`: API, health, evaluation, and observability tests
- `Dockerfile` and `docker-compose.yml`: containerized API and optional evaluation profile
- `docs/implementation-notes.md`: implementation notes from building and measuring this service
- `reports/eval_report.json` and `reports/eval_report.md`: reports from the evaluation run recorded below

## Architecture decisions

The service is a retrieve-then-generate pipeline with a local-first runtime:

1. Policy markdown is split on `##` headings into chunks. Each chunk keeps a stable document ID such as `POL-AML-001`.
2. An in-memory Okapi BM25 index ranks chunks for a question. BM25 was chosen over embeddings so the project stays deterministic, offline, and free of model downloads.
3. The generator answers from retrieved chunks and attaches citations in the form `[POL-WIRE-001]`. If `OPENAI_API_KEY` is set, the service calls an OpenAI-compatible chat API. If the key is absent, or the remote call fails, it uses a deterministic extractive generator (`local-extractive-v1`).
4. FastAPI exposes `GET /health`, `POST /v1/query`, `GET /v1/examples`, `POST /v1/evaluate`, and a console UI at `/`. Request bodies are validated with Pydantic. Validation errors return HTTP 422, and unexpected failures return a request ID without a stack trace.
5. Configuration is loaded from environment variables through `pydantic-settings`. See `.env.example`.
6. Every query writes structured JSON logs and an append-only audit event covering the question, retrieved documents, latency, and model usage.

```text
Client
  -> FastAPI (/health, /v1/query)
    -> request validation + request ID
    -> BM25 retrieval over policy chunks
    -> generator (OpenAI if configured, otherwise local extractive)
    -> structured logs + PII-redacted audit JSONL
    -> JSON response with answer, citations, retrieved chunks, latency, token usage
```

The evaluation harness reuses the same pipeline. It does not score a mocked retriever.

## Evaluation methodology

The golden dataset `northbridge-banking-policy-golden-v1` contains 16 questions. Each item lists:

- `relevant_doc_ids` for retrieval scoring
- `expected_citations` for citation scoring
- a short `reference_answer` used as labeling context

For each question the harness retrieves `k=4` chunks, generates an answer, and scores:

| Metric | Definition |
| --- | --- |
| Retrieval precision@4 | Unique retrieved document IDs that appear in `relevant_doc_ids`, divided by unique retrieved document IDs |
| Retrieval recall@4 | Relevant document IDs found in the retrieved set, divided by the number of relevant document IDs |
| Faithfulness | LLM-as-judge score from 0 to 1. With an API key, the judge model returns JSON `{score, rationale}`. Without a key, a local fallback scores the fraction of answer sentences whose content tokens are at least 60% supported by retrieved policy text |
| Citation accuracy | F1 between cited document IDs in the answer and `expected_citations` |
| Citation validity | Fraction of cited IDs that were actually retrieved |
| Latency | End-to-end pipeline time in milliseconds, summarized as mean, p50, p95, and max |
| Estimated token cost | Token counts approximated from words and punctuation, priced at $0.15 / 1M input tokens and $0.60 / 1M output tokens |

The harness writes `reports/eval_report.json` and `reports/eval_report.md`.

### Measured results

These numbers come from an actual local run on 2026-12-19 at `2026-12-19T23:22:51.454999+00:00` with no `OPENAI_API_KEY`. Generation used `local-extractive-v1`. Faithfulness used the deterministic local judge `local-faithfulness-judge-v1`. The same figures are stored in `reports/eval_report.json`.

| Metric | Value |
| --- | --- |
| Questions | 16 |
| Retrieval precision@4 | 0.6562 |
| Retrieval recall@4 | 1.0000 |
| Faithfulness | 1.0000 |
| Citation accuracy | 0.8125 |
| Citation validity | 1.0000 |
| Mean latency | 0.767 ms |
| p50 latency | 0.741 ms |
| p95 latency | 1.028 ms |
| Max latency | 1.093 ms |
| Mean prompt tokens | 400.94 |
| Mean completion tokens | 127.06 |
| Mean estimated cost | $0.00013638 |
| Total estimated cost | $0.00218205 |

Recall@4 of 1.0000 means every golden question retrieved all labeled relevant documents. Precision@4 of 0.6562 reflects extra neighboring documents that share policy vocabulary, such as fee or retention chunks retrieved beside the primary policy. Faithfulness of 1.0000 is expected for the extractive fallback, because answer sentences are copied from retrieved policy text. Citation accuracy of 0.8125 is lower than citation validity because the local generator cites every document that contributed a sentence, while some golden labels expect a single primary citation.

Quality scores are deterministic for this local retriever, generator, and judge. Latency varies slightly between runs and machines.

Re-run the harness after any retrieval or generation change. Do not treat these figures as production LLM quality numbers.

## Regulated-environment considerations

This project is a portfolio service over synthetic policies. The controls below are the ones a bank deployment would still need, implemented here at a basic but real level.

### Audit logging

- Each query writes a JSON audit event to `logs/audit.jsonl` with request ID, redacted question, retrieved document IDs, citation IDs, latency, model, provider, token counts, and estimated cost.
- Application logs are structured JSON on stdout so they can be shipped to a central log platform.
- Production policy `POL-SEC-001` in the corpus requires authentication and administrative audit logs to be retained for 18 months. This service keeps local JSONL files; a regulated deployment would forward them to immutable storage.

### PII handling

- The sample corpus contains policy rules, not customer records.
- Questions are redacted before logging. SSNs, TINs, long account numbers, emails, and phone numbers are replaced with tokens such as `[REDACTED_SSN]`.
- The API still needs the raw question to retrieve and answer. Redaction is applied to logs and audit events, not to the in-memory retrieval query.
- A production system would also encrypt audit stores, restrict log access, and avoid returning retrieved chunk text to unauthorized callers.

### Security

- Request validation rejects empty, short, or oversized questions and out-of-range `top_k` values.
- Unhandled errors return a generic message plus request ID.
- `/health` reports index readiness, document counts, and whether a remote LLM is enabled.
- Optional OpenAI credentials are read from the environment and are not logged.
- The container runs the API on port 8000 and includes a Docker health check.
- The synthetic security policy requires TLS, AES-256 at rest, MFA, and least privilege. Those platform controls belong to the hosting environment around this service.

SAR confidentiality is encoded in the corpus and in the generator prompt: the existence of a SAR must not be disclosed to a customer. This demo is an internal policy assistant, not a customer chatbot.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=src
uvicorn rag_service.api:app --host 0.0.0.0 --port 8000
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000). The console queries the service, shows citations and retrieved chunks, and can run the evaluation harness. `GET /v1` still returns the JSON endpoint index.

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Query:

```bash
curl -X POST http://127.0.0.1:8000/v1/query \
  -H 'content-type: application/json' \
  -d '{"question":"What is the cutoff time for domestic Fedwire outgoing wires?"}'
```

Run tests:

```bash
PYTHONPATH=src pytest
```

Run the evaluation harness:

```bash
PYTHONPATH=src python -m rag_service.evaluator
```

Optional remote model:

```bash
export OPENAI_API_KEY=...
export OPENAI_MODEL=gpt-4o-mini
```

## Docker

```bash
docker build -t production-rag-eval-harness:local .
docker run --rm -p 8000:8000 production-rag-eval-harness:local
```

Or:

```bash
docker compose up --build rag-api
docker compose --profile eval run --rm evaluator
```

## API

### `GET /health`

Returns service status, index readiness, document and chunk counts, active generation and judge models, and version.

### `POST /v1/query`

Request:

```json
{
  "question": "When must the bank file a Currency Transaction Report for cash activity?",
  "top_k": 4
}
```

Response includes `answer`, `citations`, `retrieved`, `latency_ms`, and `usage` with estimated token cost.

## Project layout

```text
data/policies/           Synthetic banking policy corpus
data/golden_dataset.json Labeled evaluation questions
src/rag_service/         Service, RAG core, harness, logging
tests/                   API, health, evaluation, observability tests
reports/                 JSON and Markdown evaluation reports
docs/implementation-notes.md
```

## License

MIT. See `LICENSE`.
