"""Read the version shipped with the source tree or PyInstaller bundle."""

import sys
from pathlib import Path


def current_version() -> str:
    bundle_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    try:
        return (bundle_dir / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "未知"
