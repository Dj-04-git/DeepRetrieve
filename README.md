# DeepRetrieve

A domain-independent RAG platform for scientific research intelligence. The foundation includes local settings and console logging.

## Windows development setup

Run PowerShell from the repository root with Python 3.12. Create the environment once with `python -m venv .venv`. Skip creation if it already exists.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

Expect 26 passing tests and no broken requirements. Using the environment executable directly avoids shell activation. The root package imports from the checkout.

Keep application dependencies in `requirements.txt`. The document model uses Pydantic for validation and JSON serialization.

## Register a local PDF

From the repository root, replace the example path with a permitted local PDF.

```powershell
.\.venv\Scripts\python.exe -c "from deepretrieve.registration import register_document; import sys; doc = register_document(sys.argv[1]); print(doc.document_id, doc.status, doc.storage_path)" "C:\papers\example.pdf"
```

The first import returns a UUID, `registered` and the stored path. The configured data directory contains `documents/<sha256>/original.pdf` and `document.json`. Identical bytes reuse the first registration, including its source and domain. Changed bytes create a new ID. The record contains absolute local paths.

Registration checks the extension, file existence and nonzero size. Structural validation, parsing and indexing are pending. To test without importing any papers, run `.\.venv\Scripts\python.exe -m unittest tests.test_registration -v`.

## Settings and logging

Optionally copy `.env.example` to `.env` if the local file is absent. Use unquoted KEY=VALUE lines and full-line comments. Environment variables override the file, followed by built-in defaults. Keep credentials out of the template.

- `DEEPRETRIEVE_LOG_LEVEL` defaults to INFO. DEBUG, WARNING, ERROR and CRITICAL are also supported.
- `DEEPRETRIEVE_DATA_DIR` defaults to ./data relative to the project root. Loading settings does not create directories.

Call `configure_logging()` at startup. Modules inside the package can then use `logging.getLogger(__name__)`. To check console output from PowerShell with the default settings, run

```powershell
.\.venv\Scripts\python.exe -c "from deepretrieve.logger import configure_logging; configure_logging().info('Ready')"
```

Expect a timestamp followed by ` | INFO | deepretrieve | Ready` on standard error.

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
