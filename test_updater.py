"""Checks for update source selection and the mandatory-update boundary."""

import os
import unittest
from unittest.mock import patch

from updater import StartupUpdater, update_source


class FakeApp:
    def __init__(self) -> None:
        self.error = None

    def show_update_error(self, message: str, *, can_continue: bool) -> None:
        self.error = (message, can_continue)

    def after(self, _milliseconds: int, _callback) -> None:
        pass


class UpdaterTests(unittest.TestCase):
    def test_explicit_local_source_is_used_for_upgrade_test(self) -> None:
        with patch.dict(os.environ, {"ADDITION_UPDATE_SOURCE": r"C:\test-feed"}):
            self.assertEqual(update_source(), ("local", r"C:\test-feed"))

    def test_network_failure_before_new_version_is_known_allows_current_version(self) -> None:
        app = FakeApp()
        updater = StartupUpdater(app)
        updater.events.put(("error", "offline"))
        updater._poll()
        self.assertEqual(app.error, ("更新未完成：offline", True))

    def test_failure_after_new_version_is_known_blocks_current_version(self) -> None:
        app = FakeApp()
        updater = StartupUpdater(app)
        updater.newer_version_found = True
        updater.events.put(("error", "download failed"))
        updater._poll()
        self.assertEqual(app.error, ("更新未完成：download failed", False))


if __name__ == "__main__":
    unittest.main()
