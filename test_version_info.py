"""The displayed version must come from the shipped VERSION file."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from version_info import current_version


class VersionInfoTests(unittest.TestCase):
    def test_bundled_version_is_displayed(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            (Path(temp_dir) / "VERSION").write_text("1.0.2\n", encoding="utf-8")
            with patch.object(sys, "_MEIPASS", temp_dir, create=True):
                self.assertEqual(current_version(), "1.0.2")

    def test_missing_version_is_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(sys, "_MEIPASS", temp_dir, create=True):
                self.assertEqual(current_version(), "未知")


if __name__ == "__main__":
    unittest.main()
