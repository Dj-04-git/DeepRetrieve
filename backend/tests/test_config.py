import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from deepretrieve.config import load_settings


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env_file = self.root / ".env"
        self.enterContext(patch("deepretrieve.config.PROJECT_ROOT", self.root))
        self.enterContext(patch.dict(os.environ, clear=True))

    def test_defaults_without_env_file(self):
        settings = load_settings()
        self.assertEqual(settings.log_level, "INFO")
        self.assertEqual(settings.data_dir, self.root / "data")
        self.assertEqual(settings.max_pdf_bytes, 52428800)
        self.assertEqual(settings.max_pdf_pages, 500)

    def test_pdf_limits_must_be_positive_integers(self):
        for key in ("DEEPRETRIEVE_MAX_PDF_BYTES", "DEEPRETRIEVE_MAX_PDF_PAGES"):
            for value in ("0", "-1", "1.5", ""):
                with self.subTest(key=key, value=value), patch.dict(os.environ, {key: value}):
                    with self.assertRaisesRegex(ValueError, key):
                        load_settings()

    def test_reads_file_and_resolves_relative_path(self):
        self.env_file.write_text(
            "# Local settings\n\nDEEPRETRIEVE_LOG_LEVEL = debug\n"
            "DEEPRETRIEVE_DATA_DIR=./research papers\n",
            encoding="utf-8-sig",
        )
        settings = load_settings()
        self.assertEqual(settings.log_level, "DEBUG")
        self.assertEqual(settings.data_dir, self.root / "research papers")

    def test_environment_overrides_file(self):
        self.env_file.write_text(
            "DEEPRETRIEVE_LOG_LEVEL=DEBUG\nDEEPRETRIEVE_DATA_DIR=local",
            encoding="utf-8",
        )
        directory = self.root.parent / "shared"
        os.environ["DEEPRETRIEVE_LOG_LEVEL"] = "warning"
        os.environ["DEEPRETRIEVE_DATA_DIR"] = str(directory)
        settings = load_settings()
        self.assertEqual(settings.log_level, "WARNING")
        self.assertEqual(settings.data_dir, directory)

    def test_rejects_malformed_lines(self):
        for line in ("MISSING_SEPARATOR", "=missing_key"):
            with self.subTest(line=line):
                self.env_file.write_text(line, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "KEY=VALUE"):
                    load_settings()

    def test_rejects_invalid_log_level(self):
        os.environ["DEEPRETRIEVE_LOG_LEVEL"] = "LOUD"
        with self.assertRaisesRegex(ValueError, "DEEPRETRIEVE_LOG_LEVEL"):
            load_settings()

    def test_rejects_blank_data_directory(self):
        os.environ["DEEPRETRIEVE_DATA_DIR"] = "  "
        with self.assertRaisesRegex(ValueError, "DEEPRETRIEVE_DATA_DIR"):
            load_settings()
