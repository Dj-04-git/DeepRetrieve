# Technology candidates (draft)

**Status:** Pinecone is the confirmed primary vector database, with Qdrant as the first alternative to support. Other implementation choices are proposals, based on project goals, previous experience and hardware constraints. Exact versions, licenses, free tiers and compatibility must be verified from official sources at selection time.

| Capability | Proposed starting point | Alternatives / later choices | Rationale |
|---|---|---|---|
| Language and environment | Python, venv, Git | WSL2, uv | Familiar tools and reproducible environments. |
| Document extraction | PyMuPDF, Docling | Unstructured, python-docx | Text and layout-aware parsing. |
| OCR | Tesseract or PaddleOCR (benchmark) | OCR via Docling | CPU feasibility and evidence fidelity. |
| Text embeddings | all-MiniLM-L6-v2 baseline via Sentence Transformers | BGE-M3, E5, other compact encoders | Reuse historical baseline; compare with stronger candidates. |
| Learning framework | PyTorch, Hugging Face | Sentence Transformers training APIs, PEFT where appropriate | Contrastive embedding or reranker fine-tuning. |
| Visual retrieval | ColPali/ColQwen-family experiment or compact vision encoder | OCR+caption retrieval, vision-language model | Test visual evidence and GPU/RAM trade-offs. |
| Vector storage | **Pinecone Starter (confirmed primary)** | Qdrant (first alternative); evaluate Milvus, Weaviate or other compatible stores if needed | Managed cloud index with a provider-neutral adapter. Verify alternative capabilities and recovery before switching. |
| Sparse / hybrid search | BM25 and reciprocal rank fusion | Provider-native search or application-side fusion, SPLADE | Preserve evidence IDs and evaluate each provider on the same frozen queries. |
| Reranking | Small cross-encoder | BGE reranker | Score top candidates in manageable batches. |
| Generation | Provider-neutral interface; evaluate Gemini API and small open-weight LLMs | Qwen, Llama, Mistral families | Compare answer quality, latency, privacy and cost; avoid provider lock-in. |
| Agent orchestration | Custom bounded workflow or LangGraph | Other frameworks if needed | Inspectable state and retriever selection. |
| Graph retrieval | Deferred | Neo4j, Microsoft GraphRAG | Consider only with demonstrated need for graph queries. |
| Experiment tracking | MLflow | Weights & Biases | Compare runs and record model artifacts locally. |
| Dataset versioning | Git manifests and hashes; DVC if needed | Other dataset stores | Keep training/eval artifacts reproducible without committing large files. |
| Evaluation | Custom retrieval metrics and human labels | RAGAS, DeepEval | Transparent metrics; judge models are optional aids. |
| Optimization | Batch inference, ONNX Runtime | Quantization, hosted GPU | Validate CPU performance and quality trade-offs. |
| Observability | Structured logs and timings | Langfuse, OpenTelemetry, Prometheus/Grafana | Start lightweight and correlate requests with evidence. |
| Backend | FastAPI | Flask or other service frameworks | Familiar typed Python service. |
| Metadata/storage | Local filesystem and manifest for canonical evidence; Pinecone for search | SQLite, PostgreSQL, object storage | Retain independently recoverable data and avoid unnecessary services. |
| Background jobs/cache | Start synchronous; Redis/Celery when needed | Other queue systems | Add for measured load or slow document ingestion. |
| UI | Simple demo or React | Streamlit/Gradio | Choose based on portfolio requirements and effort. |
| Packaging and CI | Docker Compose, GitHub Actions, pytest | Locust for load tests | Reproducible setup and regression checks as appropriate. |
| Scaling/serving | CPU FastAPI | vLLM/Ray Serve, AWS, Kubernetes | Consider only with actual GPU or scale requirements. |

## Vector database portability

- Configure Pinecone as the default. Qdrant is the first alternative; additional providers must implement the required search and lifecycle contract.
- Keep embedding generation independent of provider SDKs. Use provider-compatible representations of the same model and record the embedding dimension, metric, normalization, modality and schema version.
- Choose native BM25, rank fusion, filters and visual retrieval only after checking their portability or providing an explicitly evaluated application-side alternative. Native multi-vector/MaxSim support is still a model-dependent selection question.
- Prefer a single active index at the start. A replicated warm standby, backup frequency and automatic recovery are later implementation choices based on data volume, cost and uptime requirements. See ARCHITECTURE.md.

## Selection process

For each shortlisted tool, record the exact version or model checkpoint, license, Windows/WSL support, CPU RAM or GPU requirements, cost limits, integration impact and benchmark evidence. Test the lightest compatible option first and record the decision in DECISIONS.md. Hosted GPU quotas and API pricing may change; verify before using them.

## Candidate datasets

- BEIR SciFact: text retrieval comparison.
- MS MARCO or domain query/evidence pairs: supervised retriever or reranker training.
- Public scientific papers and manually labeled evidence: end-to-end research demo.
- DocVQA: visual document question answering; check fit for retrieval evaluation.
- HotpotQA: optional multi-hop reasoning experiment.
- Future finance: FinQA, TAT-QA, FinanceBench and public financial filings; DuckDB/Pandas for deterministic calculations.

Use appropriately licensed subsets. Avoid contamination between training and evaluation. Exact datasets are pending.
