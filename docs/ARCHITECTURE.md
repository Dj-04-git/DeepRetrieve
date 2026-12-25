# Architecture (proposal)

Status: preliminary. Interfaces, persistence schema and deployment topology are pending review.

## High-level data flow

```mermaid
flowchart TD
    A[Documents] --> B[Parsing and OCR]
    B --> C[Evidence with provenance]
    C --> D[Text and visual indexing]
    D --> E[Retrieval and reranking]
    Q[User query] --> F[Domain adapter and query planning]
    F --> E
    E --> G[Evidence assessment]
    G -->|Sufficient| H[Grounded generation]
    G -->|Retry within budget| F
    G -->|Budget exhausted| I[Insufficient evidence]
    H --> J[Citation validation and response]
```

The shared engine manages parsing, evidence storage/indexing, retrieval, model calls and workflow execution. The scientific adapter supplies query-specific tools, prompts and domain evaluation. Later, the financial adapter may add period-aware metadata, numeric normalization and deterministic calculation.

## Proposed data contracts

- Document: stable ID, version, source, checksum, parser version and access metadata.
- Evidence: ID, document/version, page, modality, content or reference, coordinates when available, extraction metadata.
- Retrieval result: evidence ID, score, retrieval method, rank and reranking score when applicable.
- Answer: text, cited evidence IDs and pages, status, optional structured comparisons and trace ID.
- Experiment: dataset/split IDs, model/version, configuration, code revision, metrics, hardware and artifact references.

Model and schema changes should be versioned so that re-indexing and evaluation are reproducible. A failed ingestion should leave a recoverable state. Agent loops should have explicit retry, latency and token limits.

## Provider-independent vector storage and recovery

**Confirmed design requirement:** Pinecone is the primary store; the RAG engine must be able to migrate to Qdrant or other compatible providers. The following interface and operating policy are proposed implementation details.

```mermaid
flowchart TD
    A[Ingestion and retrieval] --> B[Vector storage interface]
    B --> C[Provider selection and health]
    C --> D[Pinecone primary]
    C --> E[Qdrant alternative]
    C --> F[Other compatible adapter]
    G[Canonical corpus and index manifest] --> H[Rebuild or synchronize]
    H --> D
    H --> E
```

### Storage contract

- Core services use provider-neutral operations: initialize/validate index, batched idempotent upsert, query by modality and filter, fetch, delete, index health and readiness. Provider-specific request objects, namespace names and error codes stay in adapters.
- Use configuration (proposed key `VECTOR_DB_PROVIDER`, default `pinecone`) to assemble the adapter, with distinct credentials and index mappings per provider. An alternative can be selected without changing the ingestion, retrieval, agent or generation code.
- Define capabilities for dense, sparse, lexical, hybrid and late-interaction retrieval. Do not silently treat an unsupported capability as equivalent. Keep ranking fusion and reranking in the shared retrieval layer when portability requires it. Validate metric, model, vector dimensions, score semantics, metadata filters and authorization.
- Maintain provider-neutral stable IDs, canonical document versions, provenance, metadata, access scope, checksums and model/version/metric information. Keep original source references and parsed evidence in independent durable storage. Store embeddings in portable artifacts where feasible, or preserve the inputs and pinned model needed to regenerate them. Keep a versioned manifest, including document updates and deletions, so a provider outage does not destroy the rebuild source.
- Make ingestion idempotent and track partial indexing, failures and pending changes. Preserve delete/update history and enforce access constraints on every provider. Do not expose credentials, private data or unapproved corpora to alternative providers.

### Migration and failure recovery

1. Prepare the destination adapter and matching schema. Check required modalities and capabilities, capacity and data access policy.
2. Rebuild from the independent corpus/embedding artifacts or import a validated snapshot. Reconcile durable IDs, hashes, versions and counts; replay pending changes and deletions. Quiesce writes briefly for final reconciliation if an incremental sync mechanism is unavailable.
3. Run contract checks and the same frozen retrieval benchmark; verify citation provenance, permissions, freshness and acceptable retrieval quality. Different ANN implementations can yield different rankings.
4. Switch the selected provider through configuration only after the destination is validated. Retain the original index for rollback where available and keep it current or replay subsequent acknowledged changes before restoring traffic to it.
5. For transient failures, use timeouts, bounded retries with backoff, health checks and a circuit breaker. For prolonged outages, quota exhaustion, corruption or feature incompatibility, switch only to a healthy and sufficiently up-to-date alternative capable of serving the query. Otherwise return explicit retrieval unavailability or a clearly identified supported degraded mode; never generate an answer pretending failed retrieval succeeded.

### Implementation stages (proposal)

- Initial slice: primary Pinecone adapter, shared contract, independent corpus/manifest and recoverable indexing.
- Before production demo: implement and exercise Qdrant adapter or an equivalent selected alternative, including a controlled migration and simulated outage/rollback.
- As usage grows: consider a warm standby, durable change queue, synchronization checkpoints, lag metrics and automated failover. Account for extra storage, network, privacy and operational costs. Recovery time and data-loss objectives remain open. A configuration switch alone cannot provide instant failover to an empty or stale index.

## Proposed module ownership

| Module | Responsibility |
|---|---|
| ingestion and parsing | Source validation, extraction, OCR and provenance |
| embeddings and indexing | Model inference, provider-neutral interface, storage adapters, index lifecycle and metadata |
| retrieval and reranking | Dense, sparse, fusion, visual retrieval and ranking |
| orchestration and generation | Planning, bounded retries, provider calls and citation validation |
| domains | Scientific configuration and future financial tools |
| training and evaluation | Reproducible datasets, fine-tuning, benchmarks and ablations |
| api and demo | User-facing access and evidence display |
| operations | Experiment tracking, logging, deployment and monitoring |

Start with a small pipeline and add boundaries where they solve actual engineering needs. No repository layout or deployment topology is finalized.
