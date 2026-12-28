import hashlib
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pypdf import PdfWriter

from deepretrieve.models import Document, DocumentStatus
from deepretrieve.registration import register_document


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch("deepretrieve.config.PROJECT_ROOT", self.root))
        self.enterContext(patch.dict("os.environ", clear=True))
        self.documents = self.root / "data" / "documents"
        self.source = self.root / "paper.PDF"
        self.writer = PdfWriter()
        self.writer.add_blank_page(width=612, height=792)
        self.writer.write(self.source)

    def test_stores_large_copy_and_reloadable_record(self):
        self.writer.add_attachment("payload.bin", b"x" * (1024 * 1024))
        self.writer.write(self.source)
        content = self.source.read_bytes()
        self.assertGreater(len(content), 1024 * 1024)
        doc = register_document(self.source, domain="finance")
        folder = self.documents / hashlib.sha256(content).hexdigest()
        self.assertEqual(doc.storage_path, folder / "original.pdf")
        self.assertEqual(doc.source, str(self.source))
        self.assertEqual(doc.filename, self.source.name)
        self.assertEqual(doc.domain, "finance")
        self.assertEqual(doc.file_size, len(content))
        self.assertEqual(doc.status, DocumentStatus.REGISTERED)
        self.source.unlink()
        self.assertEqual(doc.storage_path.read_bytes(), content)
        record = (folder / "document.json").read_bytes()
        self.assertEqual(Document.model_validate_json(record), doc)

    def test_renamed_duplicate_returns_first_registration(self):
        first = register_document(self.source)
        renamed = self.source.rename(self.root / "copy.pdf")
        self.assertEqual(register_document(renamed), first)
        self.assertEqual(list(self.documents.iterdir()), [first.storage_path.parent])

    def test_changed_contents_preserve_first_copy(self):
        original = self.source.read_bytes()
        first = register_document(self.source)
        self.writer.add_blank_page(width=612, height=792)
        self.writer.write(self.source)
        second = register_document(self.source)
        self.assertNotEqual(first.document_id, second.document_id)
        self.assertEqual(first.storage_path.read_bytes(), original)

    def test_concurrent_imports_share_one_id(self):
        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(register_document, [self.source] * 3))
        self.assertEqual(len({doc.document_id for doc in results}), 1)
        self.assertEqual(len(list(self.documents.iterdir())), 1)

    def test_invalid_inputs_leave_no_records(self):
        text = self.root / "paper.txt"
        text.write_bytes(b"text")
        self.source.write_bytes(b"")
        for source, error in [
            (self.root / "missing.pdf", FileNotFoundError),
            (text, ValueError),
            (self.source, ValueError),
        ]:
            with self.subTest(source=source), self.assertRaises(error):
                register_document(source)
        self.assertFalse(self.documents.exists())

    def test_write_failure_cleans_staging_and_allows_retry(self):
        with patch.object(Path, "write_text", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                register_document(self.source)
        self.assertEqual(list(self.documents.iterdir()), [])
        self.assertTrue(register_document(self.source).storage_path.is_file())

    def test_corrupt_copy_is_detected_on_reimport(self):
        doc = register_document(self.source)
        doc.storage_path.write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "checksum"):
            register_document(self.source)
        self.assertEqual(list(self.documents.iterdir()), [doc.storage_path.parent])

    def test_inconsistent_record_is_rejected(self):
        doc = register_document(self.source)
        doc.file_size += 1
        record = doc.storage_path.parent / "document.json"
        record.write_text(doc.model_dump_json(), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "registration"):
            register_document(self.source)
