#!/usr/bin/env python3
"""Create a clean source ZIP for Mason Command Center."""

from __future__ import annotations

import zipfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import APP_VERSION
OUTPUT = ROOT.parent / f"Mason-Command-Center-v{APP_VERSION}-source.zip"
EXCLUDE_PARTS = {".git", ".venv", "__pycache__", "backups", "logs"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}


def should_include(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDE_PARTS for part in relative.parts):
        return False
    if path.suffix in EXCLUDE_SUFFIXES:
        return False
    return True


def main() -> int:
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in ROOT.rglob("*"):
            if path.is_file() and should_include(path):
                archive.write(path, path.relative_to(ROOT))
    print(f"Created {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
