# AGENTS.md

## Mission and current state

Build DeepRetrieve (working name), a domain-agnostic multimodal agentic RAG platform, with scientific research intelligence as the first application and financial document intelligence as a future extension. The goal is a strong ML engineering portfolio project with real model experiments, reproducible evaluation and a deployable system.

Current stage: Phase 1 foundation. Finalize remaining requirements alongside approved development steps.

## Learning and Development Workflow

- Work on the backend by default. Only modify or run frontend work when the user explicitly requests it.
- Check relevant prerequisites and baseline behavior at the start of each step. Run focused checks alongside implementation and review the combined result before closing the step.

- Mentor a final-year IT student preparing for ML and AI engineering roles. Aim for independent explanation, debugging and extension of every major component. Review one requirement group at a time.
- Before each milestone, explain its objective, underlying theory and math with simple examples, project need, alternatives and trade-offs, proposed changes and affected files. Wait for explicit approval before implementing.
- Implement incrementally. Walk through key code, functions, parameters and data flow. Show execution and verification commands with expected outputs, invite hands-on checks and explain errors and fixes.
- Summarize lessons, update project records and wait for confirmation before moving to the next milestone. Keep explanations concise and expand on request.

## Context and token discipline

- At the start of a session, read this file and `docs/HANDOFF.md`. Check `docs/PROGRESS.md` if implementation or milestone status matters.
- Read only the relevant sections of the documents below. Do not load every Markdown file into context by default.
- Start code exploration with `git status --short`, targeted file lists and `rg` searches when available. Inspect the smallest set of relevant files first; expand only when correctness requires it.
- Reuse existing knowledge and references. Do not re-read unchanged files, re-explain settled architecture, repeat searches, or rerun successful expensive experiments without a concrete reason.
- Exclude generated artifacts, datasets, model checkpoints, caches, virtual environments and dependency directories from broad scans. Inspect metadata, manifests or small samples instead. Never dump entire PDFs, vector indexes, logs or datasets into the conversation.
- Keep command output bounded. Report the relevant error, metric or excerpt; save lengthy experimental outputs as artifacts. Do not repeatedly poll long-running jobs.
- Implement the requested milestone with small focused changes. Reuse existing code and dependencies; avoid unrelated refactors, speculative features and redundant abstractions.
- Use straightforward reasoning for routine edits and reserve deeper investigations for model behavior, architecture, correctness and difficult failures. Avoid verbose progress narration and repeated summaries.
- Run targeted verification first. Expand to the appropriate integration checks when the change affects shared contracts or system behavior. Token savings must preserve correctness and verification.
- Update the project records once per meaningful milestone or session. Keep HANDOFF short enough for efficient startup and store durable technical details in the relevant document.
- If information is missing, resolve it from the repository or relevant official documentation where possible. Ask the user when a material product, cost or architecture decision is required. Routine reversible choices can be made and recorded.
- No fixed token quota or automatic reasoning setting is assumed by these instructions.

## Read only what the task needs

| File | Read for |
|---|---|
| docs/HANDOFF.md | Current session context and next action |
| docs/PROGRESS.md | Actual completed work, verification, blockers |
| docs/PROJECT_CONTEXT.md | Goals, scope, constraints, prior experience |
| docs/REQUIREMENTS.md | Feature behavior and acceptance criteria |
| docs/TECHNOLOGIES.md | Candidate stack and selection rationale |
| docs/ARCHITECTURE.md | Proposed interfaces and data flow |
| docs/ROADMAP.md | Milestone order and estimated effort |
| docs/DECISIONS.md | Confirmed decisions and open questions |

## Development rules

- Pinecone is the primary vector database. Keep all vendor SDK calls inside storage adapters and choose the provider through configuration. Read the vector-storage section of ARCHITECTURE.md before implementing retrieval or persistence.
- Keep canonical evidence, model versions and rebuildable index data independent of the vector database. Preserve stable IDs, filters, access constraints and provenance across providers. A fallback may serve queries only when validated for the active corpus, model and required capabilities; report retrieval unavailability when no suitable index is ready.
- Preserve domain-independent ingestion, evidence representation, retrieval and model interfaces. Put scientific and future financial behavior behind domain-specific configuration or adapters when it is genuinely needed.
- Work incrementally. For each approved ML milestone identify the baseline, evaluation data, metric, verification method and artifact before claiming an improvement.
- Use chronological or document-level splits where appropriate. Keep test data out of training and tuning. Record seeds, dataset versions, model identifiers and hardware.
- Prefer small CPU-compatible defaults. The development laptop runs Windows, has 16 GB RAM and an integrated GPU. Use a hosted GPU for experiments only when necessary and within the user's budget. Free quota availability must be checked.
- Prefer free/open-source tools. Verify official compatibility, licenses, actual model size and costs before committing to a tool. No paid service or cloud bill without user approval.
- Keep secrets in environment variables or an approved secret store. Never commit credentials, private papers, raw sensitive documents or unapproved datasets. Avoid sending private content to external model providers without authorization.
- Preserve user changes and existing behavior. Review the diff before claiming completion. Do not overwrite existing project files blindly.
- Do not claim tests, benchmarks, implementation, deployment or model quality that have not been verified. Report skipped checks and measured limitations.
- When finished, state what changed, evidence of verification, relevant decisions and the next open milestone. Update PROGRESS and HANDOFF; update DECISIONS only for decisions actually made.
