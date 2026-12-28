import io
import logging
import os
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from deepretrieve.logger import configure_logging


class LoggingTests(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("deepretrieve.config.PROJECT_ROOT", self.directory))
        self.enterContext(patch.dict(os.environ, clear=True))
        self.output = self.enterContext(redirect_stderr(io.StringIO()))

        # Restore shared logging state even when a test fails.
        self.logger = logging.getLogger("deepretrieve")
        self.addCleanup(self.logger.setLevel, self.logger.level)
        self.enterContext(patch.object(self.logger, "propagate", True))
        self.enterContext(patch.object(self.logger, "handlers", []))
        self.addCleanup(self.close_handlers)

    def close_handlers(self):
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
            handler.close()

    def test_default_level_and_child_format(self):
        configure_logging()
        child = logging.getLogger("deepretrieve.ingestion")
        child.debug("hidden")
        child.info("ready")
        lines = self.output.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].endswith(" | INFO | deepretrieve.ingestion | ready"))

    def test_reconfiguration_updates_level_without_duplicates(self):
        (self.directory / ".env").write_text(
            "DEEPRETRIEVE_LOG_LEVEL=WARNING", encoding="utf-8"
        )
        logger = configure_logging()
        logger.info("hidden")
        os.environ["DEEPRETRIEVE_LOG_LEVEL"] = "DEBUG"
        self.assertIs(configure_logging(), logger)
        logger.debug("visible")
        lines = self.output.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].endswith(" | DEBUG | deepretrieve | visible"))

    def test_root_logger_is_independent(self):
        root = logging.getLogger()
        original = root.level, root.handlers[:]
        logger = configure_logging()
        self.assertEqual((root.level, root.handlers), original)
        self.assertFalse(logger.propagate)

    def test_invalid_level_leaves_logger_unchanged(self):
        logger = configure_logging()
        original = logger.level, logger.handlers[:]
        os.environ["DEEPRETRIEVE_LOG_LEVEL"] = "INVALID"
        with self.assertRaisesRegex(ValueError, "DEEPRETRIEVE_LOG_LEVEL"):
            configure_logging()
        self.assertEqual((logger.level, logger.handlers), original)
