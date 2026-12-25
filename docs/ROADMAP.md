# Development roadmap (proposal)

Planning estimates assume roughly 2–3 hours per day, a narrow demo corpus and access to free hosted GPU time as needed. Calendar dates and scope depend on the approved requirements.

## Before Week 1

- Confirm functional and non-functional requirements.
- Select baseline dataset and model; verify tool compatibility and cost.
- Decide whether to reuse AdvancedTrack or start a clean repository.
- Agree architecture, evaluation splits and the first implementation milestone.

## Proposed 14-week scientific roadmap

| Week | Milestone | Exit evidence |
|---|---|---|
| 1 | Set up environment, agreed repo and document ingestion | Reproducible setup and import of a small PDF set with provenance. |
| 2 | Chunking, evaluation corpus and Pinecone dense baseline | Provider-neutral contract, independent evidence/manifest, labeled queries and baseline Recall@K/latency. |
| 3 | Sparse retrieval and fusion | BM25, dense and fused results measured on same queries. |
| 4 | Cross-encoder reranker | Ranking ablation and quality/latency comparison. |
| 5 | Prepare supervised examples and hard negatives | Versioned train/validation pairs and leakage audit. |
| 6 | Fine-tune compact retriever | Held-out baseline comparison, configuration and artifact. |
| 7 | Layout and table extraction | Page-linked evidence for representative tables and captions. |
| 8 | Visual retrieval and OCR | Separate visual evaluation, quality and resource benchmark. |
| 9 | Research QA and cross-document reasoning | Reproducible examples of comparative answers with evidence. |
| 10 | Agent workflow and answer verification | Bounded retry trace, citations and abstention checks. |
| 11 | Experiment and system observability | Reproducible MLflow run and retrieval/generation traces. |
| 12 | Optimize inference, document updates and provider recovery | CPU latency/memory benchmark, update/delete checks, Qdrant adapter or selected alternative, migration and outage/rollback drill. |
| 13 | API, demo, containers and CI | Working end-to-end demo and targeted regression checks. |
| 14 | Final benchmark and portfolio presentation | README, architecture, measured ablations, limitations, demo and deployment guide. |

## Future FinTech extension (optional proposal)

| Week | Focus | Exit evidence |
|---|---|---|
| 15 | Select filings and finance eval set; add financial metadata | Period/company/unit provenance and frozen evaluation set. |
| 16 | Financial table extraction and retrieval adaptation | Financial table/evidence benchmark. |
| 17 | Deterministic calculations and numerical reasoning | Reproducible calculations with cited operands and normalized units. |
| 18 | Compare companies and evaluate the adapter | Finance-specific answer and numerical accuracy results; shared core regression checks. |

Provider-recovery timing is preliminary; an always-on standby is a future option if availability requirements justify its cost.

The core project is complete when its agreed scientific use case, model experiment and operational demo are verified. Financial extension scheduling remains undecided.
