"""Service layer for Mason Command Center settings."""

from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path

from app.config import DATA_DIR
from app.models.settings import AppSettings


class SettingsService:
    """Load, save, reset, and export application settings."""

    STORAGE_DIR = Path(DATA_DIR) / "settings"
    STORAGE_FILE = STORAGE_DIR / "settings.json"

    @classmethod
    def _ensure_storage(cls) -> None:
        cls.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        if not cls.STORAGE_FILE.exists():
            cls.save_settings(AppSettings())

    @classmethod
    def load_settings(cls) -> AppSettings:
        """Load settings from disk."""
        cls._ensure_storage()
        try:
            with cls.STORAGE_FILE.open("r", encoding="utf-8") as file:
                raw_settings = json.load(file)
        except (json.JSONDecodeError, OSError):
            raw_settings = {}

        return AppSettings.from_dict(raw_settings if isinstance(raw_settings, dict) else {})

    @classmethod
    def save_settings(cls, settings: AppSettings) -> AppSettings:
        """Save settings to disk."""
        cls.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        settings.touch()
        with cls.STORAGE_FILE.open("w", encoding="utf-8") as file:
            json.dump(settings.to_dict(), file, indent=2)
        return settings

    @classmethod
    def reset_settings(cls) -> AppSettings:
        """Restore default settings."""
        settings = AppSettings()
        cls.save_settings(settings)
        return settings

    @classmethod
    def export_data_backup(cls, destination_folder: str | Path | None = None) -> tuple[bool, str]:
        """Export a copy of user data to a timestamped backup folder."""
        source = Path(DATA_DIR)
        backup_root = Path(destination_folder) if destination_folder else source / "backups"
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_folder = backup_root / f"mason-command-center-backup-{timestamp}"

        try:
            backup_folder.mkdir(parents=True, exist_ok=True)
            for folder_name in ("notes", "projects", "launcher", "settings", "chat"):
                folder = source / folder_name
                if folder.exists():
                    shutil.copytree(folder, backup_folder / folder_name, dirs_exist_ok=True)
        except OSError as exc:
            return False, f"Backup failed: {exc}"

        return True, f"Backup created: {backup_folder}"
