import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

from pypdf import PdfWriter

from deepretrieve.api import library
from deepretrieve.metadata import MetadataStore
from deepretrieve.models import DocumentStatus
from deepretrieve.registration import register_with_result


class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch("deepretrieve.config.PROJECT_ROOT", self.root))
        self.enterContext(patch.dict(os.environ, clear=True))
        self.data = self.root / "data"
        self.store = MetadataStore(self.data)
        self.source = self.root / "Researcher's study.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=300, height=500)
        writer.write(self.source)

    def test_restart_reads_sqlite_without_json(self):
        doc, _ = register_with_result(self.source)
        reopened = MetadataStore(self.data)
        self.assertEqual(reopened.get(doc.document_id), doc)
        self.assertIsNone(reopened.get(doc.document_id, 2))
        with patch.object(Path, "read_bytes", side_effect=AssertionError("Read sidecar")):
            response = library()
        self.assertEqual(response["documents"][0]["filename"], self.source.name)
        self.assertNotIn("storage_path", response["documents"][0])

    def test_duplicate_reuses_one_row(self):
        first, _ = register_with_result(self.source)
        duplicate, created = register_with_result(self.source.rename(self.root / "copy.pdf"))
        self.assertFalse(created)
        self.assertEqual(first.document_id, duplicate.document_id)
        self.assertEqual(self.store.list_documents(), ([first], 0))

    def test_conflicting_identity_cannot_replace_record(self):
        first, _ = register_with_result(self.source)
        conflict = first.model_copy(update={"document_id": uuid4()})
        with self.assertRaisesRegex(ValueError, "another document"):
            self.store.register(conflict)
        self.assertEqual(self.store.get(first.document_id), first)

    def test_import_is_repeatable_and_preserves_sidecars(self):
        doc, _ = register_with_result(self.source)
        record = doc.storage_path.with_name("document.json")
        raw = record.read_bytes()
        self.store.path.unlink()
        invalid = self.data / "documents" / ("b" * 64)
        invalid.mkdir()
        (invalid / "document.json").write_text("{", encoding="utf-8")
        (self.data / "documents" / ".pending-test").mkdir()
        for _ in range(2):
            self.assertEqual(self.store.list_documents(), ([doc], 1))
        self.assertEqual(record.read_bytes(), raw)

    def test_recovery_after_database_failure(self):
        with patch.object(MetadataStore, "register", side_effect=sqlite3.OperationalError):
            with self.assertRaises(sqlite3.OperationalError):
                register_with_result(self.source)
        docs, skipped = self.store.list_documents()
        self.assertEqual(skipped, 0)
        self.assertEqual(len(docs), 1)
        self.assertEqual(register_with_result(self.source), (docs[0], False))

    def test_deleted_legacy_record_stays_hidden(self):
        doc, _ = register_with_result(self.source)
        self.store.path.unlink()
        doc.set_status(DocumentStatus.DELETED)
        doc.storage_path.with_name("document.json").write_text(
            doc.model_dump_json(), encoding="utf-8"
        )
        self.assertEqual(self.store.list_documents(), ([], 0))
        self.assertEqual(self.store.get(doc.document_id).status, DocumentStatus.DELETED)
