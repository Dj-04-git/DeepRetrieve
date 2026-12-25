# DeepRetrieve | Codex project context

Initial planning package for the Domain-Agnostic Multimodal Agentic RAG Platform.

**Prepared:** 23 December 2026  
**Updated:** 25 December 2026  
**Stage:** Requirements and technology selection  
**Working name:** DeepRetrieve

## Use in Windows

1. Extract the ZIP into the project directory so AGENTS.md is at the repository root and the Markdown documents are in docs/.
2. If integrating with an existing repository such as AdvancedTrack, review any existing AGENTS.md or documentation and merge the guidance before replacing files. The choice to reuse that repository is still open.
3. In Command Prompt, change to the project directory (example):

   ```cmd
   cd /d D:\DeepRetrieve
   codex
   ```

4. Give Codex the following initial prompt:

   > Read AGENTS.md and docs/HANDOFF.md. We are still defining project requirements and technologies. Review only the relevant project context and decisions. Summarize the approved scope and help finalize the functional and non-functional requirements. Do not generate application code or install dependencies during this planning step. Record decisions we actually approve.

## Working with ChatGPT and Codex

Use this repository as the shared reference. Discuss requirements and design in ChatGPT, update the relevant Markdown files, and use Codex for approved implementation tasks. After a development session, bring docs/HANDOFF.md and any changed decision or progress entries back to ChatGPT. This is a file-based handoff workflow.

## Document map

- [AGENTS.md](AGENTS.md) — development and context-use guidance.
- [PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md) — project purpose and constraints.
- [REQUIREMENTS.md](docs/REQUIREMENTS.md) — proposed feature and quality requirements.
- [TECHNOLOGIES.md](docs/TECHNOLOGIES.md) — technology candidates.
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) — preliminary design.
- [ROADMAP.md](docs/ROADMAP.md) — estimated weekly milestones.
- [DECISIONS.md](docs/DECISIONS.md) — decisions and open questions.
- [PROGRESS.md](docs/PROGRESS.md) — project status.
- [HANDOFF.md](docs/HANDOFF.md) — concise session handoff.

Pinecone is the confirmed primary vector database. Provider portability and recovery requirements are documented in ARCHITECTURE.md and REQUIREMENTS.md. Qdrant is the first planned alternative.

All documents are editable Markdown. No application source or dependency installation is included.
