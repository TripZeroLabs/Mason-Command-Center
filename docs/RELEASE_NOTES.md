# Release Notes

## v1.0.0 - Phase 10 Packaging & Release Prep

Mason Command Center has reached its first stable release path. The Hex Command UI is frozen, and the core developer workspace features are in place.

### Included

- Hex Command UI with polished sidebar branding
- Startup splash experience
- Mason Notes workspace
- Mason Projects workspace
- Mason AI Chat with Ollama-ready service and offline fallback
- Mason Launcher
- Live System Monitor
- Persistent Settings
- Local data backup
- Diagnostics, smoke tests, and release checks
- PyInstaller build configuration
- Linux and Windows build scripts

### Build

Use `requirements-dev.txt` for release tooling.

```bash
pip install -r requirements-dev.txt
python scripts/release_check.py
./scripts/build_linux.sh
```

### UI

The UI remains frozen for v1.0.0. No cosmetic redesign was added in this phase.
