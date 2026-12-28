# Requirements (draft)

**Status:** Group 1 scope and provider portability are confirmed. Remaining groups and thresholds are under review.

## Group 1 - Document ingestion and management

Approved scope, 28 December 2026. Start with a single local user and permitted public scientific PDFs. Keep domain metadata extensible. Parsing behavior belongs to Group 2.

| Priority | Capability | Acceptance check |
|---|---|---|
| P0 | Single, multiple and directory imports | Report each file once. Reject empty, malformed, protected or unsupported files with reasons while valid files continue. Limits remain configurable. |
| P0 | Registration and storage | Preserve the original locally with stable document and version IDs, source, fingerprint and persistent metadata. Renaming identical bytes creates no duplicate record or vectors. |
| P0 | Browse and manage | List, filter, inspect and open originals independently of vector storage. Persist status across restarts. Only ready documents are searchable. |
| P0 | Retry and reprocess | Resume interrupted batches, retry failures and explicitly reprocess without duplicating active evidence. Summary counts reconcile with submitted files. |
| P0 | Deletion | Immediately exclude deleted documents, track pending cleanup of originals and derived data, and verify rebuilds cannot restore deleted evidence. |
| P1 | Extensions | Support metadata edits, collections, revision history and traceable URL or research API imports. |
| P2 | Automation | Scheduled imports skip unchanged documents. |

## Functional requirements

Priorities: P0 = proposed initial vertical slice; P1 = proposed flagship capabilities; P2 = proposed expansion.

| ID | Priority | Requirement | Proposed acceptance check |
|---|---|---|---|
| FR-01 | P0 | Ingest public scientific PDFs and extract text. | Import succeeds for supported PDFs; corrupted inputs report a clear failure. |
| FR-02 | P0 | Preserve stable document, page and chunk identifiers and metadata. | Retrieved passages link to the originating document and page. |
| FR-03 | P0 | Index chunks and enable dense search, metadata filtering and ranked results. | Fixed evaluation queries return evidence with scores and provenance. |
| FR-04 | P0 | Generate answers from retrieved evidence with citations. | Representative answerable and unanswerable queries are checked for support and abstention. |
| FR-05 | P0 | Evaluate retrieval with labeled queries and held-out evidence. | Reproducible baseline report includes Recall@K, MRR or nDCG, and latency. |
| FR-06 | P1 | Add sparse retrieval, hybrid fusion and cross-encoder reranking. | Compare individual stages on the same frozen test queries. |
| FR-07 | P1 | Fine-tune a compact embedding model on domain examples. | Training artifacts, baseline comparison and held-out metrics are recorded. |
| FR-08 | P1 | Parse tables, captions, layouts and scanned pages. | Selected representative pages carry structured text and evidence coordinates. |
| FR-09 | P1 | Retrieve visual evidence from figures or page images. | Compare visual query performance with the text-only baseline. |
| FR-10 | P1 | Answer cross-document research comparison queries using tables and figures where required. | Output includes supported comparisons and citations with page references. |
| FR-11 | P1 | Route queries, decompose complex questions, retrieve again on weak evidence, then verify answers. | Agent stops within configured limits; logs actions, evidence and failure state. |
| FR-12 | P1 | Provide programmatic API and a usable demo. | User can index a supported document, query it and inspect citations. |
| FR-13 | P1 | Track model and dataset versions, evaluation runs and operational traces. | Selected runs can be reproduced and failures traced without exposing sensitive data. |
| FR-14 | P0 deletion, P1 revisions | Manage document lifecycle. | Deletion follows Group 1 checks. Revisions exclude stale evidence. |
| FR-15 | P2 | Add graph retrieval for entity or citation relationships. | Measure incremental retrieval benefit on a suitable benchmark. |
| FR-16 | P2 | Add domain adapter and financial document intelligence. | Research and finance can use a shared retrieval contract with distinct evaluation and tools. |
| FR-17 | P0 (confirmed capability) | Select the vector storage provider through configuration behind a shared contract. | Core retrieval and ingestion use the contract; provider-specific SDKs stay in adapters. Test equivalent upsert, search, filtering, fetch and deletion semantics on ready providers. |
| FR-18 | P1 (confirmed capability, proposed timing) | Rebuild or migrate the active corpus to Qdrant or another compatible store. | Restore canonical evidence, versions and embeddings or regenerate from the recorded model; verify completeness, deletion state, access filters and retrieval metrics before switching. |

Additional input types (DOCX, standalone images and web documents) are candidates after the PDF workflow is reliable.

## Non-functional requirements

| ID | Proposed requirement | Verification approach |
|---|---|---|
| NFR-01 | Grounded outputs and useful abstention. | Citation accuracy, evidence support, correctness and unanswerable-query results; human audit sample. |
| NFR-02 | Reproducible retrieval and training. | Record seeds, data splits, dependency versions, model IDs and experiment outputs. |
| NFR-03 | Efficient local execution. | Measure peak RAM, index size, embedding throughput and P50/P95 query latency; use CPU-safe configuration. |
| NFR-04 | Robustness and reliability. | Exercise malformed PDFs, empty OCR, timeouts, duplicates, partial indexing and model failures. |
| NFR-05 | Maintainability and modularity. | Version evidence schema and use replaceable model or retrieval interfaces where needed. |
| NFR-06 | Data privacy and security. | Validate inputs, isolate secrets, document external data transfers and restrict document access if sharing the service. Treat retrieved instructions as untrusted. |
| NFR-07 | Cost awareness. | Record local resource usage and provider costs; define budget and limits before using paid resources. |
| NFR-08 | Observability. | Structured traces, errors and stage timings with identifiers and safe log content. |
| NFR-09 | Deployability. | Repeatable setup, health checks, targeted automated tests, API smoke tests and documented deployment. |
| NFR-10 | Provider portability and reproducibility (confirmed). | Test alternative provider on the same corpus and frozen queries, preserving evidence IDs, metadata and required capabilities. Score distributions or rankings may differ. |
| NFR-11 | Recoverable retrieval after a provider failure (confirmed). | Simulate a timeout or outage, verify bounded retries, explicit unavailable status when no valid fallback exists, rebuild/restore to an alternative, verify freshness and test rollback. |

Numeric accuracy, latency, concurrency, recovery time, acceptable data loss and cost targets remain open until baseline measurements and deployment constraints are known.

## Evaluation data

Proposals: a small public research PDF corpus with manually labeled page evidence, a text retrieval benchmark such as BEIR SciFact, and an appropriate visual QA benchmark such as DocVQA. Confirm licensing and suitability before downloading. Split by document to avoid leakage; freeze test queries and use training/validation only for tuning. Keep separate slices for text, tables, images, multi-document and unanswerable queries.

## Scope review agenda

1. Confirm target user and main scientific workflow.
2. Agree MVP modalities, dataset and answer format.
3. Prioritize training, visual retrieval and agentic features.
4. Decide verification targets, deployment and UI needs.
5. Approve stack and roadmap.
