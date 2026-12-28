import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from deepretrieve.api import library
from deepretrieve.duplicates import TEXT_KEY
from deepretrieve.registration import register_with_result


class DuplicateTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch("deepretrieve.config.PROJECT_ROOT", self.root))
        self.enterContext(patch.dict(os.environ, clear=True))

    def pdf(self, name, text):
        path = self.root / name
        writer = PdfWriter()
        writer.add_metadata({"/Title": name})
        page = writer.add_blank_page(width=612, height=792)
        if text:
            font = DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            })
            page["/Resources"][NameObject("/Font")] = DictionaryObject({NameObject("/F1"): font})
            stream = DecodedStreamObject()
            stream.set_data(f"BT /F1 12 Tf 10 50 Td ({text}) Tj ET".encode())
            page[NameObject("/Contents")] = stream
        writer.write(path)
        return path

    def test_renamed_copy_skips_text_extraction(self):
        path = self.pdf("paper.pdf", "Accuracy 91.5")
        first, created = register_with_result(path)
        self.assertTrue(created)
        with patch("deepretrieve.registration.text_fingerprint") as extract:
            second, created = register_with_result(path.rename(self.root / "copy.pdf"))
            extract.assert_not_called()
        self.assertFalse(created)
        self.assertEqual(first.document_id, second.document_id)

    def test_matching_text_preserves_different_files(self):
        for filename, text in [
            ("a.pdf", "Accuracy 91.5"),
            ("b.pdf", "Accuracy    91.5"),
            ("c.pdf", "Accuracy 91.6"),
            ("d.pdf", "accuracy 91.5"),
        ]:
            doc, created = register_with_result(self.pdf(filename, text))
            self.assertTrue(created)
            self.assertIsNotNone(doc.metadata[TEXT_KEY])
        rows = {d["filename"]: d for d in library()["documents"]}
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows["a.pdf"]["match_group"], rows["b.pdf"]["match_group"])
        self.assertNotEqual(rows["a.pdf"]["document_id"], rows["b.pdf"]["document_id"])
        for name in ("c.pdf", "d.pdf"):
            self.assertEqual(rows[name]["text_check"], "no_match")

    def test_blank_files_do_not_match(self):
        for name in ("a.pdf", "b.pdf"):
            register_with_result(self.pdf(name, ""))
        self.assertEqual([d["text_check"] for d in library()["documents"]],
                         ["unavailable", "unavailable"])

    def test_legacy_record_matches_without_rewriting(self):
        first, _ = register_with_result(self.pdf("a.pdf", "Result A"))
        # Simulate a pre-SQLite library so the next listing must import the JSON.
        (self.root / "data" / "metadata.sqlite3").unlink()
        del first.metadata[TEXT_KEY]
        record = first.storage_path.with_name("document.json")
        original = first.model_dump_json().encode()
        record.write_bytes(original)
        register_with_result(self.pdf("b.pdf", "Result A"))
        self.assertEqual([d["text_check"] for d in library()["documents"]], ["match", "match"])
        self.assertEqual(record.read_bytes(), original)

    def test_text_failure_does_not_block_registration(self):
        with (
            patch("deepretrieve.duplicates.PdfReader", side_effect=ValueError),
            self.assertLogs("deepretrieve.duplicates", level="WARNING"),
        ):
            doc, created = register_with_result(self.pdf("a.pdf", "Result"))
        self.assertTrue(created)
        self.assertIsNone(doc.metadata[TEXT_KEY])
