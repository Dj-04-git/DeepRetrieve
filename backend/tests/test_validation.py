import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pypdf import PdfWriter

from deepretrieve.registration import register_document
from deepretrieve.validation import PDFValidationError


class PDFValidationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch("deepretrieve.config.PROJECT_ROOT", self.root))
        self.enterContext(patch.dict(os.environ, clear=True))
        self.source = self.root / "sample.pdf"

    def write_pdf(self, pages=1, password=None):
        writer = PdfWriter()
        for _ in range(pages):
            writer.add_blank_page(width=612, height=792)
        if password is not None:
            writer.encrypt(password)
        writer.write(self.source)

    def assert_rejected(self, reason):
        with self.assertRaisesRegex(PDFValidationError, reason):
            register_document(self.source)
        self.assertFalse(list((self.root / "data" / "documents").glob("*")))
        self.assertTrue(self.source.exists())

    def test_disguised_file(self):
        self.source.write_bytes(b"plain text")
        self.assert_rejected("signature")

    def test_truncated_pdf(self):
        self.write_pdf()
        self.source.write_bytes(self.source.read_bytes()[:-50])
        self.assert_rejected("Malformed")

    def test_encrypted_files_including_empty_password(self):
        for password in ("test", ""):
            with self.subTest(password=password):
                self.write_pdf(password=password)
                self.assert_rejected("Encrypted")

    def test_no_pages(self):
        self.write_pdf(pages=0)
        self.assert_rejected("no pages")

    def test_byte_limit_is_inclusive(self):
        self.write_pdf()
        size = self.source.stat().st_size
        os.environ["DEEPRETRIEVE_MAX_PDF_BYTES"] = str(size - 1)
        self.assert_rejected("bytes")
        os.environ["DEEPRETRIEVE_MAX_PDF_BYTES"] = str(size)
        self.assertEqual(register_document(self.source).file_size, size)

    def test_page_limit_is_inclusive(self):
        self.write_pdf(pages=2)
        os.environ["DEEPRETRIEVE_MAX_PDF_PAGES"] = "1"
        self.assert_rejected("pages")
        os.environ["DEEPRETRIEVE_MAX_PDF_PAGES"] = "2"
        self.assertEqual(register_document(self.source).metadata["page_count"], 2)

    def test_inconsistent_page_count(self):
        self.write_pdf(pages=2)
        data = self.source.read_bytes().replace(b"/Count 2", b"/Count 1")
        self.source.write_bytes(data)
        self.assert_rejected("Inconsistent")
