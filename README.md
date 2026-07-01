# Mason Command Center

A modern desktop productivity hub for developers featuring notes, project management, planning, system monitoring, AI chat, settings, backups, and quick-launch tools. Built with Python and CustomTkinter.

## Current Version

`1.0.0`

## Status

Phase 10 prepares Mason Command Center for its first stable release. The Hex Command UI is frozen and the project now includes release checks, packaging scripts, and PyInstaller build configuration.

## Features

- Hex Command desktop UI
- Startup splash experience
- Mason Notes workspace
- Mason Projects workspace
- Mason AI Chat with Ollama-ready service and offline fallback
- Mason Launcher for tools, URLs, folders, and commands
- Live System Monitor
- Persistent Settings
- Local data backup
- Health-check, smoke-test, and release-check scripts
- PyInstaller packaging setup

## Run Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Developer Checks

```bash
python scripts/smoke_test.py
python scripts/health_check.py
python scripts/release_check.py
```

## Build Release

```bash
pip install -r requirements-dev.txt
./scripts/build_linux.sh
```

Windows PowerShell:

```powershell
pip install -r requirements-dev.txt
.\scripts\build_windows.ps1
```

## Project Structure

```text
app/
├── core/
├── database/
├── models/
├── services/
├── ui/
├── utils/
├── views/
└── widgets/
```

## UI Freeze

The Hex Command UI is frozen after `v0.2.8`. New work should focus on features, bug fixes, data functionality, diagnostics, and release readiness.
