"""Checks for update source selection and the mandatory-update boundary."""

import os
import unittest
from unittest.mock import patch

from updater import StartupUpdater, update_source


class FakeApp:
    def __init__(self) -> None:
        self.error = None
        self.home_shown = False
        self.update_required = False

    def show_update_error(self, message: str) -> None:
        self.error = message

    def show_home(self) -> None:
        self.home_shown = True

    def show_update_status(self, _message: str) -> None:
        pass

    def show_update_required(self) -> None:
        self.update_required = True

    def after(self, _milliseconds: int, _callback) -> None:
        pass


class UpdaterTests(unittest.TestCase):
    def test_explicit_local_source_is_used_for_upgrade_test(self) -> None:
        with patch.dict(os.environ, {"ADDITION_UPDATE_SOURCE": r"C:\test-feed"}):
            self.assertEqual(update_source(), ("local", r"C:\test-feed"))

    def test_packaged_app_ignores_environment_override(self) -> None:
        with patch.dict(os.environ, {"ADDITION_UPDATE_SOURCE": r"C:\fake-feed"}), patch("updater.sys.frozen", True, create=True), patch("updater.sys._MEIPASS", r"C:\missing-bundle", create=True):
            self.assertIsNone(update_source())

    def test_network_failure_blocks_current_version(self) -> None:
        app = FakeApp()
        updater = StartupUpdater(app)
        updater.events.put(("error", "offline"))
        updater._poll()
        self.assertEqual(app.error, "更新未完成：offline")
        self.assertFalse(app.home_shown)

    def test_failure_after_new_version_is_known_blocks_current_version(self) -> None:
        app = FakeApp()
        updater = StartupUpdater(app)
        updater.events.put(("found", None))
        updater._poll()
        self.assertTrue(app.update_required)
        self.assertFalse(app.home_shown)
        updater.events.put(("error", "download failed"))
        updater._poll()
        self.assertEqual(app.error, "更新未完成：download failed")
        self.assertFalse(app.home_shown)

    def test_download_without_update_info_stays_blocked(self) -> None:
        app = FakeApp()
        updater = StartupUpdater(app)
        updater.download()
        self.assertEqual(app.error, "找不到新版資訊，請重新檢查。")
        self.assertFalse(app.home_shown)

    def test_packaged_app_without_source_blocks_use(self) -> None:
        app = FakeApp()
        updater = StartupUpdater(app)
        with patch("updater.update_source", return_value=None), patch("updater.sys.frozen", True, create=True):
            updater.start()
        self.assertEqual(app.error, "找不到更新來源，無法確認是否為最新版本。")
        self.assertFalse(app.home_shown)

    def test_source_checkout_without_config_can_open_for_development(self) -> None:
        app = FakeApp()
        updater = StartupUpdater(app)
        with patch("updater.update_source", return_value=None), patch("updater.sys.frozen", False, create=True):
            updater.start()
        self.assertTrue(app.home_shown)


if __name__ == "__main__":
    unittest.main()
