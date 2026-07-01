"""Service layer for Mason Launcher shortcuts."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

from app.config import DATA_DIR
from app.models.launcher_item import LauncherItem


class LauncherService:
    """Load, save, search, and launch shortcuts."""

    STORAGE_DIR = Path(DATA_DIR) / "launcher"
    STORAGE_FILE = STORAGE_DIR / "launcher_items.json"

    @classmethod
    def _ensure_storage(cls) -> None:
        cls.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        if not cls.STORAGE_FILE.exists():
            cls.save_items(cls.default_items())

    @classmethod
    def default_items(cls) -> list[LauncherItem]:
        """Return starter shortcuts for a developer workstation."""
        home = Path.home()
        projects = home / "Projects"
        terminal_cmd = "gnome-terminal" if sys.platform.startswith("linux") else "cmd"

        return [
            LauncherItem(
                name="VS Code",
                command="code .",
                item_type="Command",
                description="Open the current project workspace in Visual Studio Code.",
                icon="⌘",
                is_pinned=True,
            ),
            LauncherItem(
                name="Terminal",
                command=terminal_cmd,
                item_type="Command",
                description="Open a new terminal session.",
                icon=">_",
                is_pinned=True,
            ),
            LauncherItem(
                name="Projects Folder",
                command=str(projects if projects.exists() else home),
                item_type="Folder",
                description="Open your main projects directory.",
                icon="▱",
                is_pinned=True,
            ),
            LauncherItem(
                name="GitHub",
                command="https://github.com/TripZeroLabs",
                item_type="URL",
                description="Open the TripZero Labs GitHub organization.",
                icon="GH",
                is_pinned=True,
            ),
            LauncherItem(
                name="ChatGPT",
                command="https://chatgpt.com/",
                item_type="URL",
                description="Open ChatGPT in your browser.",
                icon="AI",
                is_pinned=True,
            ),
            LauncherItem(
                name="Ollama",
                command="ollama list",
                item_type="Command",
                description="Check installed local AI models.",
                icon="◈",
            ),
        ]

    @classmethod
    def load_items(cls) -> list[LauncherItem]:
        """Load launcher shortcuts from disk."""
        cls._ensure_storage()
        try:
            with cls.STORAGE_FILE.open("r", encoding="utf-8") as file:
                raw_items = json.load(file)
        except (json.JSONDecodeError, OSError):
            raw_items = []

        items = [LauncherItem.from_dict(item) for item in raw_items if isinstance(item, dict)]
        if not items:
            items = cls.default_items()
            cls.save_items(items)

        return sorted(items, key=lambda item: (not item.is_pinned, item.name.lower()))

    @classmethod
    def save_items(cls, items: list[LauncherItem]) -> None:
        """Save launcher shortcuts to disk."""
        cls.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        with cls.STORAGE_FILE.open("w", encoding="utf-8") as file:
            json.dump([item.to_dict() for item in items], file, indent=2)

    @classmethod
    def search_items(cls, query: str = "", item_type: str = "All") -> list[LauncherItem]:
        """Search shortcuts by name, description, command, and type."""
        items = cls.load_items()
        query = query.strip().lower()

        if item_type != "All":
            items = [item for item in items if item.item_type == item_type]

        if query:
            items = [
                item
                for item in items
                if query in item.name.lower()
                or query in item.description.lower()
                or query in item.command.lower()
                or query in item.item_type.lower()
            ]

        return items

    @classmethod
    def upsert_item(cls, item: LauncherItem) -> LauncherItem:
        """Create or update a shortcut."""
        items = cls.load_items()
        replaced = False
        item.touch()

        for index, existing in enumerate(items):
            if existing.item_id == item.item_id:
                items[index] = item
                replaced = True
                break

        if not replaced:
            items.append(item)

        cls.save_items(items)
        return item

    @classmethod
    def delete_item(cls, item_id: str) -> None:
        """Delete one shortcut."""
        items = [item for item in cls.load_items() if item.item_id != item_id]
        cls.save_items(items)

    @classmethod
    def toggle_pin(cls, item_id: str) -> LauncherItem | None:
        """Pin or unpin a shortcut."""
        items = cls.load_items()
        selected: LauncherItem | None = None

        for item in items:
            if item.item_id == item_id:
                item.is_pinned = not item.is_pinned
                item.touch()
                selected = item
                break

        cls.save_items(items)
        return selected

    @classmethod
    def launch_item(cls, item_id: str) -> tuple[bool, str]:
        """Launch a shortcut and return a success flag plus status message."""
        items = cls.load_items()
        item = next((shortcut for shortcut in items if shortcut.item_id == item_id), None)
        if item is None:
            return False, "Shortcut not found."

        if not item.command.strip():
            return False, "Shortcut command is empty."

        try:
            cls._launch(item)
        except FileNotFoundError as exc:
            return False, f"Command not found: {exc.filename}"
        except Exception as exc:  # noqa: BLE001 - user-facing launcher should not crash app
            return False, f"Launch failed: {exc}"

        item.mark_launched()
        cls.save_items(items)
        return True, f"Launched {item.name}."

    @staticmethod
    def _launch(item: LauncherItem) -> None:
        """Launch the item using the best platform-specific method."""
        command = item.command.strip()

        if item.item_type == "URL":
            import webbrowser

            webbrowser.open(command)
            return

        if item.item_type == "Folder":
            path = Path(os.path.expanduser(command)).resolve()
            if sys.platform.startswith("linux"):
                subprocess.Popen(["xdg-open", str(path)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                os.startfile(path)  # type: ignore[attr-defined]
            return

        if sys.platform.startswith("linux"):
            subprocess.Popen(shlex.split(command), cwd=Path.cwd())
        elif sys.platform == "darwin":
            subprocess.Popen(shlex.split(command), cwd=Path.cwd())
        else:
            subprocess.Popen(command, shell=True, cwd=Path.cwd())
