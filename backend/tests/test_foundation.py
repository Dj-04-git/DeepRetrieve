import sys
import tomllib
import unittest
from pathlib import Path

import deepretrieve


ROOT = Path(__file__).resolve().parents[1]


class FoundationTests(unittest.TestCase):
    def test_import_uses_this_checkout(self):
        self.assertEqual(
            Path(deepretrieve.__file__).resolve(), ROOT / "deepretrieve" / "__init__.py"
        )

    def test_development_runtime(self):
        with (ROOT / "pyproject.toml").open("rb") as metadata:
            project = tomllib.load(metadata)["project"]
        self.assertEqual(project["name"], deepretrieve.__name__)
        self.assertEqual(sys.version_info[:2], (3, 12))
