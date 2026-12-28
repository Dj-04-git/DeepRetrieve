"""Loopback API and optional built React client for the local library."""

import logging
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .config import PROJECT_ROOT, load_settings
from .duplicates import TEXT_KEY, legacy_fingerprint
from .metadata import MetadataStore
from .models import Document
from .registration import register_with_result
from .validation import PDFValidationError

app = FastAPI(title="DeepRetrieve")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
log = logging.getLogger(__name__)


def summary(doc: Document) -> dict:
    # Only expose fields needed by the local UI, never the original path.
    return {
        **doc.model_dump(mode="json", include={
            "document_id", "filename", "file_size", "checksum", "status",
            "created_at", "version", "domain",
        }),
        "pages": doc.metadata.get("page_count"),
    }


@app.get("/api/library")
def library():
    settings = load_settings()
    records = []
    groups = {}
    try:
        documents, skipped = MetadataStore(settings.data_dir).list_documents()
    except (OSError, sqlite3.Error, ValueError) as exc:
        log.exception("Metadata catalog unavailable")
        raise HTTPException(503, "Local metadata catalog unavailable.") from exc
    for doc in documents:
        digest = doc.metadata.get(TEXT_KEY)
        if TEXT_KEY not in doc.metadata:
            original = doc.storage_path
            try:
                stat = original.stat()
                digest = legacy_fingerprint(original, stat.st_mtime_ns, stat.st_size)
            except OSError:
                digest = None
        row = summary(doc)
        row["text_check"] = "no_match" if digest else "unavailable"
        if isinstance(digest, str) and digest:
            groups.setdefault(digest, []).append(row)
        records.append(row)
    for group in groups.values():
        if len(group) > 1:
            for row in group:
                row["text_check"] = "match"
                row["match_group"] = group[0]["document_id"]
    return {
        "documents": records,
        "skipped": skipped,
        "max_bytes": settings.max_pdf_bytes,
        "max_pages": settings.max_pdf_pages,
    }


@app.post("/api/documents")
async def upload(request: Request, filename: str):
    # Require a non-simple browser request. Cross-origin uploads have no CORS grant.
    if request.headers.get("content-type") != "application/pdf":
        raise HTTPException(415, "Expected a PDF upload.")
    if (not filename.lower().endswith(".pdf") or len(filename) > 255
            or any(c in filename for c in "/\\") or not filename.isprintable()):
        raise HTTPException(400, "Choose a file with a valid .pdf filename.")
    limit = load_settings().max_pdf_bytes
    with TemporaryDirectory() as folder:
        source = Path(folder) / "upload.pdf"
        with source.open("wb") as output:
            async for chunk in request.stream():
                if output.tell() + len(chunk) > limit:
                    raise HTTPException(413, f"PDF exceeds the limit of {limit} bytes.")
                output.write(chunk)
        try:
            doc, created = await run_in_threadpool(
                register_with_result, source, uploaded_name=filename
            )
        except PDFValidationError as exc:
            raise HTTPException(422, str(exc)) from exc
        except (OSError, ValueError, sqlite3.Error) as exc:
            log.exception("Local registration failed")
            raise HTTPException(500, "Could not save or verify the local copy.") from exc
    return {"document": summary(doc), "created": created}


dist = PROJECT_ROOT / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
