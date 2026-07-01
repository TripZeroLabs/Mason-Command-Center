#!/usr/bin/env python3
"""Run release-readiness checks for Mason Command Center."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMANDS = [
    [sys.executable, "scripts/smoke_test.py"],
    [sys.executable, "scripts/health_check.py"],
]


def main() -> int:
    for command in COMMANDS:
        print(f"\n$ {' '.join(command)}")
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode != 0:
            print("Release check failed.")
            return result.returncode
    print("\nRelease checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
