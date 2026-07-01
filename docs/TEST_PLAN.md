# Test Plan

## Version

`0.9.0`

## Manual Smoke Test

Run from the project root:

```bash
source .venv/bin/activate
python scripts/smoke_test.py
python scripts/health_check.py
python main.py
```

## Feature Checks

- Splash screen loads and closes cleanly.
- Home dashboard opens by default or follows saved startup page setting.
- Notes can be created, edited, searched, pinned, and deleted.
- Projects can be created, edited, searched, pinned, and deleted.
- AI Chat opens with offline fallback if Ollama is unavailable.
- Launcher shortcuts can be created, edited, pinned, deleted, and launched.
- System monitor refreshes without freezing the UI.
- Settings save and persist after restart.
- Backup button creates a timestamped backup folder.

## UI Freeze Rule

The Hex Command UI is frozen. Phase 9 only allows bug fixes, diagnostics, documentation, and release-readiness improvements.
