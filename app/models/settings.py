"""Application settings data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass(slots=True)
class AppSettings:
    """Persistent user preferences for Mason Command Center."""

    user_display_name: str = "Dylan"
    startup_view: str = "Home"
    default_ai_model: str = "llama3.2"
    include_notes_context: bool = True
    include_projects_context: bool = True
    autosave_interval_seconds: int = 30
    backup_enabled: bool = True
    backup_folder: str = "data/backups"
    confirm_delete: bool = True
    show_splash_screen: bool = True
    settings_id: str = field(default_factory=lambda: str(uuid4()))
    updated_at: str = field(default_factory=_now)

    @classmethod
    def from_dict(cls, data: dict) -> "AppSettings":
        """Build settings from stored JSON data."""
        return cls(
            settings_id=str(data.get("settings_id") or uuid4()),
            user_display_name=str(data.get("user_display_name", "Dylan")),
            startup_view=str(data.get("startup_view", "Home")),
            default_ai_model=str(data.get("default_ai_model", "llama3.2")),
            include_notes_context=bool(data.get("include_notes_context", True)),
            include_projects_context=bool(data.get("include_projects_context", True)),
            autosave_interval_seconds=int(data.get("autosave_interval_seconds", 30) or 30),
            backup_enabled=bool(data.get("backup_enabled", True)),
            backup_folder=str(data.get("backup_folder", "data/backups")),
            confirm_delete=bool(data.get("confirm_delete", True)),
            show_splash_screen=bool(data.get("show_splash_screen", True)),
            updated_at=str(data.get("updated_at", _now())),
        )

    def to_dict(self) -> dict:
        """Convert settings to JSON-safe data."""
        return {
            "settings_id": self.settings_id,
            "user_display_name": self.user_display_name,
            "startup_view": self.startup_view,
            "default_ai_model": self.default_ai_model,
            "include_notes_context": self.include_notes_context,
            "include_projects_context": self.include_projects_context,
            "autosave_interval_seconds": self.autosave_interval_seconds,
            "backup_enabled": self.backup_enabled,
            "backup_folder": self.backup_folder,
            "confirm_delete": self.confirm_delete,
            "show_splash_screen": self.show_splash_screen,
            "updated_at": self.updated_at,
        }

    def touch(self) -> None:
        """Mark settings as updated."""
        self.updated_at = _now()
