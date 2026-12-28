"""SQLite metadata catalog backed by recoverable document registrations."""

from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
from uuid import UUID

from .models import Document, DocumentStatus


# Derive queryable columns from the validated record so they cannot drift apart.
SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    record TEXT NOT NULL CHECK (json_valid(record)),
    document_id TEXT AS (json_extract(record, '$.document_id')) NOT NULL,
    version INTEGER AS (json_extract(record, '$.version')) NOT NULL,
    checksum TEXT AS (json_extract(record, '$.checksum')) NOT NULL UNIQUE,
    filename TEXT AS (json_extract(record, '$.filename')) NOT NULL,
    domain TEXT AS (json_extract(record, '$.domain')) NOT NULL,
    status TEXT AS (json_extract(record, '$.status')) NOT NULL,
    created_at TEXT AS (json_extract(record, '$.created_at')) NOT NULL,
    page_count INTEGER AS (json_extract(record, '$.metadata.page_count')),
    text_checksum TEXT AS (json_extract(record, '$.metadata.text_sha256_v1')),
    UNIQUE (document_id, version)
)
"""


class MetadataStore:
    def __init__(self, data_dir: Path):
        self.path = data_dir / "metadata.sqlite3"
        self.documents = data_dir / "documents"

    @contextmanager
    def _connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.execute(SCHEMA)
            yield db

    @staticmethod
    def _insert(db: sqlite3.Connection, doc: Document) -> Document:
        db.execute(
            "INSERT INTO documents(record) VALUES (?) ON CONFLICT(checksum) DO NOTHING",
            (doc.model_dump_json(),),
        )
        row = db.execute(
            "SELECT record FROM documents WHERE checksum = ?", (doc.checksum,)
        ).fetchone()
        stored = Document.model_validate_json(row[0])
        if (stored.document_id, stored.version) != (doc.document_id, doc.version):
            raise ValueError("Checksum already belongs to another document revision")
        return stored

    def register(self, doc: Document) -> Document:
        """Repeated imports must not reset a newer processing status."""
        with self._connect() as db:
            return self._insert(db, doc)

    def get(self, document_id: UUID, version: int = 1) -> Document | None:
        with self._connect() as db:
            row = db.execute(
                "SELECT record FROM documents WHERE document_id = ? AND version = ?",
                (str(document_id), version),
            ).fetchone()
        return Document.model_validate_json(row[0]) if row else None

    def list_documents(self) -> tuple[list[Document], int]:
        """Recover unindexed folders from older installs or interrupted writes."""
        skipped = 0
        with self._connect() as db:
            known = {row[0] for row in db.execute("SELECT checksum FROM documents")}
            for folder in self.documents.glob("*"):
                if folder.name in known or folder.name.startswith(".") or not folder.is_dir():
                    continue
                try:
                    doc = Document.model_validate_json((folder / "document.json").read_bytes())
                    original = folder / "original.pdf"
                    if (doc.checksum != folder.name or doc.storage_path != original
                            or doc.file_size != original.stat().st_size):
                        raise ValueError("Registration does not match its stored PDF")
                    self._insert(db, doc)
                except (OSError, ValueError, sqlite3.IntegrityError):
                    skipped += 1
            rows = db.execute(
                """SELECT record FROM documents WHERE status NOT IN (?, ?)
                   ORDER BY created_at DESC, document_id""",
                (DocumentStatus.DELETED, DocumentStatus.DELETION_PENDING),
            )
            return [Document.model_validate_json(row[0]) for row in rows], skipped
