# Decision log

Last updated: 29 December 2026.

## Confirmed

| ID | Decision | Rationale |
|---|---|---|
| D-001 | Build a domain-agnostic multimodal agentic RAG platform. | Reusable engineering project with modern ML and retrieval capabilities. |
| D-002 | Scientific research intelligence is the first use case. | Meaningful text, table and figure retrieval and evaluation. |
| D-003 | FinTech is a future extension. | Reuse core engine with financial data, rules and tools. |
| D-004 | Target ML engineering portfolio value. | Demonstrate actual model work and end-to-end engineering evidence. |
| D-005 | Plan requirements and technologies before implementation. | Learn and agree scope before coding. |
| D-006 | Local constraints: Windows, 16 GB RAM, integrated GPU; prefer free tools. | Keep workflow feasible on the user's hardware. |
| D-007 | Use Markdown context files to hand off work between ChatGPT and terminal Codex. | Preserve project context and avoid repeated repository analysis. |
| D-008 | Use Pinecone as primary vector database (Starter preferred). Approved 25 December 2026. | Managed cloud service, fits initial hardware and budget constraints. |
| D-009 | Make vector storage provider-independent and provision migration and recovery to Qdrant or another compatible provider. Approved 25 December 2026. | Avoid dependence on one vendor; permit growth, outage recovery and feature-driven changes. |
| D-010 | Follow the Learning and Development Workflow in AGENTS.md. Confirmed 25 December 2026. | Build independent ML engineering skills through guided practice, approval before implementation and confirmation before advancing. |
| D-011 | 28 December 2026. Adopt Group 1 scope in REQUIREMENTS.md and refine remaining requirements during development. | Start with reproducible local PDF ingestion and defer remote sources. |
| D-012 | 28 December 2026. Initial development baseline uses Python 3.12, venv, unittest and a root package. | Verified locally without external runtime dependencies. Revisit compatibility when selecting ML tools. |
| D-013 | 28 December 2026. Track application dependencies in requirements.txt. Use standard-library settings and console logging for Step 1.2. | No external runtime packages required. Environment variables override local settings. |

## Document model

D-014 (28 December 2026). Use Pydantic 2.11.2 for validated document revisions and JSON serialization. Keep UUID and revision number stable during processing. The shared model accepts domain-specific metadata and is independent of persistence.

## Local registration

D-015 (28 December 2026). Stage the PDF and JSON record together under the configured data root, then publish the directory under its SHA-256 checksum. In the single-user library identical content reuses the original registration. Changed content receives a new ID until explicit revision management is implemented.

## PDF validation

D-016 (28 December 2026). Use pypdf 6.14.2 in strict mode before publishing the staged copy. Reject encryption and unreadable page trees. Start with configurable limits of 50 MiB and 500 pages, pending measurements on representative papers.

## Local web workspace

D-017 (28 December 2026). Use React and Vite in frontend/ with a Python FastAPI adapter in backend/. Share validation, registration and the existing local library across CLI and browser. Serve the build on loopback with Uvicorn. Customer authentication, deployment and multi-user isolation remain open.

## Duplicate review

D-018 (29 December 2026). Byte identity alone reuses a registration. Matching NFC and whitespace-normalized extracted text flags distinct files for review because images and layout can vary. Store a versioned digest for new records and compute legacy digests without rewriting original metadata.

## Metadata persistence

D-019 (29 December 2026). Use Python's built-in SQLite for the local catalog. Constrain checksum and document ID/version uniqueness. Preserve PDF and JSON files as recovery inputs. Publishing files before the SQL insert lets a later library read reconcile an interrupted registration.

## Open decisions

| ID | Topic | Candidate direction |
|---|---|---|
| O-001 | Working name and repository | DeepRetrieve; reuse AdvancedTrack or new repository. |
| O-002 | MVP scope and main user workflow | Research-paper comparison with page citations; confirm modalities and input types. |
| O-003 | Datasets and evaluation | Public paper corpus, text/visual benchmarks and document-level splits. |
| O-004 | Retrieval, visual and generative models | CPU-friendly baseline, compare stronger models before selection. |
| O-005 | Infrastructure | Pinecone primary; local Docker services where needed; hosted GPU and wider deployment undecided. |
| O-006 | Training and evaluation strategy | Contrastive retriever fine-tuning and held-out ablations. |
| O-007 | Acceptance targets and timeline | Measure baselines before setting numbers; 14-week roadmap proposed. |
| O-008 | Agent workflow | Custom Python or LangGraph; retry and budget policy. |
| O-009 | FinTech and graph expansion | Future scope; no commitment to schedule or tool. |
| O-010 | Testing and deployment standards | Agree targeted automated/manual checks, UI and serving expectations. |
| O-011 | Provider recovery policy | Confirm supported operations and model modalities, initial cold versus warm standby, sync method, recovery targets and cost; automatic failover remains a proposal. |

## Update convention

When a decision is approved, record its date, chosen option, reasoning and implications. Keep proposals separate until settled. If a confirmed decision changes, record the superseding decision and update the affected documents. Routine implementation choices may be documented as appropriate without requiring user approval.
