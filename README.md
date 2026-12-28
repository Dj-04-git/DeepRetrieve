# DeepRetrieve

A domain-independent RAG platform for scientific research intelligence. Step 1.1 provides the local Python environment and package skeleton.

## Windows development setup

Run PowerShell from the repository root with Python 3.12. Create the environment once with `python -m venv .venv`. Skip creation if it already exists.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

Expect two passing foundation tests and no broken requirements. Using the environment executable directly avoids shell activation. The root package imports from the checkout. No package installation is required.

Declare shared runtime dependencies in `pyproject.toml` as they are approved. Keep development tools separate from runtime dependencies. The initial tests use the standard library. Keep local secrets in environment variables and private files under ignored `data/`. No credentials are needed and no .env file is loaded. Deployment configuration remains open.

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
