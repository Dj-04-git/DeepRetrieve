# Project context

## Confirmed direction

- Project: Domain-Agnostic Multimodal Agentic RAG Platform.
- Primary use case: Scientific Research Intelligence.
- Future extension: Financial Document Intelligence (FinTech).
- Product strategy: reusable RAG engine with domain-specific behavior where needed.
- Purpose: a flagship ML Engineer / Applied AI Engineer portfolio project that demonstrates model development, evaluation and engineering.
- Vector database: Pinecone (Starter preferred), with a provider-independent storage interface and provision to migrate or recover using Qdrant or another compatible provider.
- Planning first: finalize requirements and the stack before implementation.
- Constraints: Windows, 16 GB RAM, integrated GPU; use free/open-source tools where practical.

DeepRetrieve is a working title; naming remains flexible.

## Problem statement

Research papers contain relevant evidence in prose, tables, figures and scanned pages. Researchers need to locate and compare this evidence across documents, obtain grounded answers, and trace claims to sources. The platform should support document understanding, high-quality retrieval and evidence-based generation. Its reusable engine should later support financial reports with adaptations for units, periods and numerical computation.

Example query: "Compare the accuracy and limitations of the methods in these three papers. Extract the performance figures from tables and cite the source pages."

## Prior learning

The user previously built an AdvancedTrack prototype with Python, PyMuPDF, python-docx, Sentence Transformers (all-MiniLM-L6-v2), Qdrant in Docker and a Gemini API integration. Prior reported tests covered document ingestion, chunking, 128 indexed vectors and top-k retrieval. Generation was noticeably slow in prior reported runs. These are historical results of another repository; inspect and verify before reusing them. No current repository contents have been checked for DeepRetrieve.

The user is learning RAG from fundamentals: TF-IDF, BM25, reciprocal rank fusion, ANN search, LLM sampling and benchmarking. Explain unfamiliar concepts before implementing complex components.

## Proposed engineering outcomes

- Compare sparse and dense retrievers, hybrid fusion and cross-encoder reranking.
- Fine-tune a compact retrieval model using training pairs and hard negatives, and evaluate it against a pretrained baseline.
- Retrieve evidence from text, tables and visual page content with traceable metadata.
- Build bounded agentic workflows, grounded answers and provenance.
- Track model versions, experiments and performance. Demonstrate service deployment, monitoring and failure handling.
- Publish reproducible measured results, architecture, limitations and demo.

## Hardware and budget

Develop on native Windows or WSL2 if necessary. Keep local models small, process documents in batches, and benchmark CPU inference. Use free hosted GPU sessions for training subject to quota, access and data terms. Use Pinecone Starter for the initial index, retain independent evidence and rebuild artifacts, and keep local Qdrant available as a candidate recovery target. Keep other services lightweight; defer heavyweight infrastructure. Paid upgrades and other cloud choices remain open.

## FinTech extension concept

Reuse ingestion, storage, retrieval, orchestration, serving and evaluation infrastructure. Add financial filing parsing, company and reporting-period metadata, currency/scale normalization, calculation tools, domain-specific models as needed, and financial evaluation. Initial scientific benchmarks must be established before deciding the extension's implementation scope.
