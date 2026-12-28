# DeepRetrieve

A domain-independent RAG platform for scientific research intelligence. The local document library supports upload, validation and registration. Search currently matches filenames only.

## Windows development setup

Run PowerShell from the repository root with Python 3.12. Create the environment once with `python -m venv .venv`. Skip creation if it already exists.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s backend -t backend -v
.\.venv\Scripts\python.exe -m pip check
```

Expect 45 passing backend tests and no broken requirements. Using the environment executable directly avoids shell activation.

## Backend and metadata storage

Run the API from the repository root with Python 3.12 and the project environment activated.

```powershell
python -m uvicorn deepretrieve.api:app --app-dir backend --reload
```

Open [the library API](http://127.0.0.1:8000/api/library) to load the catalog. No frontend setup is required.

The first registration or library request creates `metadata.sqlite3` under the configured data directory. SQLite stores each document revision and exposes filename, checksum, page count, status and other fields as queryable columns. PDFs remain on disk. Library reads check for unindexed folders and import valid JSON registrations without changing their IDs or rewriting the files. The response's `skipped` count includes unreadable or inconsistent registrations. Fix access or restore the files and request the library again to retry.

Once indexed, the SQLite record is used for listings. Keep the database, original PDFs and registration JSON files together when backing up the library. Editing a JSON file does not update an existing database row.

Keep application dependencies in `requirements.txt`. The document model uses Pydantic for validation and JSON serialization.

## Run the local workspace

From the repository root with Node 22.13.1 and npm 10, install frontend dependencies once, build and serve both parts.

```powershell
Push-Location frontend
npm.cmd ci
npm.cmd run build
Pop-Location
.\.venv\Scripts\python.exe -m uvicorn deepretrieve.api:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open [the library](http://127.0.0.1:8000). For subsequent launches only the last command is needed. Stop with Ctrl+C. This local single-user server has no authentication. Keep it on loopback. Uploading stores the file on this computer. Use permitted public PDFs.

- `backend/deepretrieve/api.py` serves the built app, lists local JSON records at `GET /api/library` and accepts one PDF body at `POST /api/documents?filename=paper.pdf`. The registration module validates and stores it.
- `frontend/src/library/` contains the React upload and library views and API client. For live editing keep Python running and run `npm.cmd run dev` from `frontend/` in a second terminal. Open the URL Vite prints. Rebuild for the single-server view.
- From `frontend/`, run `npm.cmd test` with Chrome and Python 3.12 installed. This builds the UI and uses Playwright with a temporary data directory and a separate API port.
- The root `.env`, `data/`, `.venv/` and `requirements.txt` are shared across launch modes.

## Register a local PDF

From the repository root, replace the example path with a permitted local PDF.

```powershell
Push-Location backend
..\.venv\Scripts\python.exe -c "from deepretrieve.registration import register_document; import sys; doc = register_document(sys.argv[1]); print(doc.document_id, doc.status, doc.storage_path)" "C:\papers\example.pdf"
Pop-Location
```

The first import returns a UUID, `registered` and the stored path. The configured data directory contains `documents/<sha256>/original.pdf` and `document.json`. Identical bytes reuse the first registration, including its source and domain. Changed bytes create a new ID. The record contains absolute local paths.

Registration checks extension, size, PDF signature and page structure before publishing. It rejects encrypted files (including empty passwords) and zero-page documents. Strict parsing may reject recoverable files. Blank and scanned pages are allowed. Validation does not render pages or verify every embedded stream. New records store the page count in metadata. From `backend/`, run `..\.venv\Scripts\python.exe -m unittest tests.test_validation tests.test_registration -v` to test with generated PDFs.

## Duplicate review

Identical bytes reuse one record. Open a row marked **Text match** to see other files with the same extracted text after Unicode NFC and whitespace normalization. Case, punctuation and numbers matter. Images and layout can differ. All distinct files remain available.

New registrations store a text digest. Older files are compared on library load with an in-memory cache. PDFs without usable text get file checks only. OCR and similarity scoring remain future work.

## Settings and logging

Optionally copy `.env.example` to `.env` if the local file is absent. Use unquoted KEY=VALUE lines and full-line comments. Environment variables override the file, followed by built-in defaults. Keep credentials out of the template.

- `DEEPRETRIEVE_LOG_LEVEL` defaults to INFO. DEBUG, WARNING, ERROR and CRITICAL are also supported.
- `DEEPRETRIEVE_DATA_DIR` defaults to ./data relative to the project root. Loading settings does not create directories.
- `DEEPRETRIEVE_MAX_PDF_BYTES` defaults to 52428800 (50 MiB).
- `DEEPRETRIEVE_MAX_PDF_PAGES` defaults to 500. Both PDF limits are inclusive positive integers.

Call `configure_logging()` at startup. Modules inside the package can then use `logging.getLogger(__name__)`. To check console output from PowerShell with the default settings, run

```powershell
Push-Location backend
..\.venv\Scripts\python.exe -c "from deepretrieve.logger import configure_logging; configure_logging().info('Ready')"
Pop-Location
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
