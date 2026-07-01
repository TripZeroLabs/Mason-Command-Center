$ErrorActionPreference = "Stop"

Write-Host "[Mason Command Center] Running release checks..."
python scripts/smoke_test.py
python scripts/health_check.py

Write-Host "[Mason Command Center] Building Windows executable with PyInstaller..."
pyinstaller --clean --noconfirm MasonCommandCenter.spec

Write-Host "[Mason Command Center] Build complete: dist\MasonCommandCenter.exe"
