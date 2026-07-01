#!/usr/bin/env python3
"""Run Mason Command Center diagnostics without opening the desktop UI."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.services.diagnostics_service import DiagnosticsService


def main() -> int:
    results = DiagnosticsService.run_all()
    print("Mason Command Center Health Check")
    print("-" * 36)
    for result in results:
        print(result.as_line())
    return 1 if any(result.status == "FAIL" for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
