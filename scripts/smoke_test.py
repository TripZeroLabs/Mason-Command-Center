#!/usr/bin/env python3
"""Import core modules to catch broken imports before launching the UI."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

MODULES = (
    "app.config",
    "app.core.app",
    "app.services.ai_service",
    "app.services.chat_service",
    "app.services.diagnostics_service",
    "app.services.launcher_service",
    "app.services.notes_service",
    "app.services.projects_service",
    "app.services.settings_service",
    "app.services.system_service",
    "app.services.theme_service",
    "app.views.ai_chat_view",
    "app.views.home_view",
    "app.views.launcher_view",
    "app.views.notes_view",
    "app.views.planner_view",
    "app.views.projects_view",
    "app.views.settings_view",
    "app.views.system_view",
    "app.ui.main_window",
    "app.ui.sidebar",
    "app.ui.splash_screen",
)


def main() -> int:
    import importlib

    print("Mason Command Center Smoke Test")
    print("-" * 34)
    for module_name in MODULES:
        importlib.import_module(module_name)
        print(f"✓ imported {module_name}")
    print("\nSmoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
