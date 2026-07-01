#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[Mason Command Center] Running release checks..."
python scripts/smoke_test.py
python scripts/health_check.py

echo "[Mason Command Center] Building Linux executable with PyInstaller..."
pyinstaller --clean --noconfirm MasonCommandCenter.spec

echo "[Mason Command Center] Build complete: dist/MasonCommandCenter"
