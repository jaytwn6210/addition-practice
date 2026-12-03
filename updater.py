"""Startup update checks for installed Velopack builds.

The packaged configuration contains only a public update location. A local
directory can be used by the isolated upgrade test.
"""

import json
import os
import queue
import sys
import threading
from pathlib import Path
from typing import Any

from velopack import GithubSource, UpdateManager


def update_source() -> tuple[str, str] | None:
    override = os.environ.get("ADDITION_UPDATE_SOURCE") if not getattr(sys, "frozen", False) else None
    if override:
        return ("github", override) if override.startswith("https://github.com/") else ("local", override)

    bundle_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    config_path = bundle_dir / "release_config.json"
    if not config_path.is_file():
        return None
    config = json.loads(config_path.read_text(encoding="utf-8"))
    source = config.get("source", "")
    kind = config.get("source_type", "")
    if not source:
        return None
    if kind not in ("github", "local"):
        raise ValueError("Unknown update source type")
    return kind, source


class StartupUpdater:
    """Check and download in a worker; keep all Tk calls on the UI thread."""

    def __init__(self, app: Any) -> None:
        self.app = app
        self.events: queue.SimpleQueue[tuple[str, Any]] = queue.SimpleQueue()
        self.manager: UpdateManager | None = None
        self.update_info: Any = None

    def start(self) -> None:
        self.manager = None
        self.update_info = None
        try:
            source = update_source()
        except (OSError, ValueError, json.JSONDecodeError) as error:
            self.app.show_update_error(f"更新設定無法讀取：{error}")
            return
        if source is None:
            if getattr(sys, "frozen", False):
                self.app.show_update_error("找不到更新來源，無法確認是否為最新版本。")
            else:
                self.app.show_home()
            return
        self.app.show_update_status("正在檢查是否有新版本…")
        thread = threading.Thread(target=self._check, args=(source,), daemon=True)
        thread.start()
        self.app.after(100, self._poll)

    def _check(self, source: tuple[str, str]) -> None:
        try:
            kind, location = source
            self.manager = UpdateManager(GithubSource(location) if kind == "github" else location)
            info = self.manager.check_for_updates()
            if info is None:
                self.events.put(("current", None))
                return
            self.update_info = info
            self.events.put(("found", None))
        except Exception as error:
            self.events.put(("error", str(error)))

    def download(self) -> None:
        if self.manager is None or self.update_info is None:
            self.app.show_update_error("找不到新版資訊，請重新檢查。")
            return
        self.app.show_update_status("正在下載更新…")
        thread = threading.Thread(target=self._download, daemon=True)
        thread.start()
        self.app.after(100, self._poll)

    def _download(self) -> None:
        try:
            assert self.manager is not None and self.update_info is not None
            self.manager.download_updates(
                self.update_info, lambda progress: self.events.put(("progress", progress))
            )
            self.events.put(("ready", None))
        except Exception as error:
            self.events.put(("error", str(error)))

    def _poll(self) -> None:
        while not self.events.empty():
            event, detail = self.events.get_nowait()
            if event == "current":
                self.app.show_home()
                return
            if event == "found":
                self.app.show_update_required()
                return
            elif event == "progress":
                self.app.show_update_status(f"正在下載更新… {detail}%")
            elif event == "ready":
                self.app.show_update_status("下載完成，正在安裝新版…")
                self.app.after(100, self._apply)
                return
            elif event == "error":
                self.app.show_update_error(f"更新未完成：{detail}")
                return
        self.app.after(100, self._poll)

    def _apply(self) -> None:
        try:
            assert self.manager is not None and self.update_info is not None
            self.manager.apply_updates_and_restart(self.update_info)
            self.app.show_update_error("更新程式未重新啟動，請重試。")
        except Exception as error:
            self.app.show_update_error(f"安裝新版失敗：{error}")
