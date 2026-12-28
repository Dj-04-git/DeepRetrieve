import unittest
from uuid import UUID

from pydantic import ValidationError

from deepretrieve.models import Document, DocumentStatus


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.fields = dict(
            filename="paper.pdf", file_type="pdf", file_size=1024,
            checksum="a" * 64, storage_path="data/paper.pdf",
            source="local", domain="science",
        )

    def test_new_records_have_independent_ids_and_metadata(self):
        first, second = Document(**self.fields), Document(**self.fields)
        self.assertIsInstance(first.document_id, UUID)
        self.assertNotEqual(first.document_id, second.document_id)
        self.assertEqual(first.version, 1)
        self.assertEqual(first.status, DocumentStatus.REGISTERED)
        first.metadata["authors"] = ["Ada"]
        self.assertEqual(second.metadata, {})

    def test_invalid_fields(self):
        for key, value in [
            ("file_size", 0), ("file_size", -1), ("version", 0), ("version", True),
            ("status", "unknown"), ("checksum", "invalid"), ("filename", " "),
        ]:
            with self.subTest(key=key, value=value), self.assertRaises(ValidationError):
                Document(**{**self.fields, key: value})

    def test_domain_metadata_round_trip(self):
        for domain, metadata in [("science", {"authors": ["Ada"]}), ("finance", {"year": 2026})]:
            doc = Document(**{**self.fields, "domain": domain}, metadata=metadata,
                           access_metadata={"owner": "local"})
            self.assertEqual(Document.model_validate_json(doc.model_dump_json()), doc)

    def test_identity_is_stable(self):
        doc = Document(**self.fields)
        with self.assertRaises(ValidationError):
            doc.document_id = UUID(int=0)
        with self.assertRaises(ValidationError):
            doc.version = 2

    def test_invalid_update_preserves_state(self):
        doc = Document(**self.fields)
        before = doc.model_dump()
        with self.assertRaises(ValidationError):
            doc.set_status(DocumentStatus.FAILED, error=" ")
        self.assertEqual(doc.model_dump(), before)

    def test_processing_retry_and_deletion(self):
        doc = Document(**self.fields)
        identity = doc.document_id
        doc.set_status(DocumentStatus.PROCESSING)
        doc.set_status(DocumentStatus.FAILED, error="Parse failed")
        self.assertEqual(doc.error_message, "Parse failed")
        doc.set_status(DocumentStatus.PROCESSING)
        self.assertIsNone(doc.error_message)
        doc.set_status(DocumentStatus.READY)
        self.assertTrue(doc.is_ready)
        for status in (DocumentStatus.DELETION_PENDING, DocumentStatus.DELETED):
            doc.set_status(status)
            self.assertFalse(doc.is_ready)
        self.assertEqual(doc.document_id, identity)
        self.assertGreaterEqual(doc.updated_at, doc.created_at)
