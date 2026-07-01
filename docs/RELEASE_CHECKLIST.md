# v1.0.0 Release Checklist

## Pre-release

- [ ] Run `python scripts/release_check.py`
- [ ] Run `python main.py` and manually verify splash startup
- [ ] Verify Notes create/edit/search/pin/delete
- [ ] Verify Projects create/edit/search/pin/delete
- [ ] Verify AI Chat opens with Ollama fallback
- [ ] Verify Launcher shortcuts create/edit/delete/launch
- [ ] Verify System Monitor refreshes
- [ ] Verify Settings save and backup works
- [ ] Confirm UI freeze remains intact

## Build

Linux:

```bash
pip install -r requirements-dev.txt
./scripts/build_linux.sh
```

Windows PowerShell:

```powershell
pip install -r requirements-dev.txt
.\scripts\build_windows.ps1
```

## GitHub Release

- [ ] Tag release as `v1.0.0`
- [ ] Upload source ZIP
- [ ] Upload executable build if available
- [ ] Paste release notes from `docs/RELEASE_NOTES.md`
- [ ] Add screenshots after final review
