#!/usr/bin/env python3
"""Remove generated build artifacts."""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = [ROOT / "build", ROOT / "dist"]

for target in TARGETS:
    if target.exists():
        shutil.rmtree(target)
        print(f"Removed {target}")

for spec_backup in ROOT.glob("*.spec.bak"):
    spec_backup.unlink()
    print(f"Removed {spec_backup}")
