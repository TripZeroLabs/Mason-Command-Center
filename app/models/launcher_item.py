"""Launcher item data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass(slots=True)
class LauncherItem:
    """Represents one quick-launch shortcut."""

    name: str
    command: str
    item_type: str = "Command"
    description: str = ""
    icon: str = "↗"
    is_pinned: bool = False
    item_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)
    launch_count: int = 0
    last_launched_at: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "LauncherItem":
        """Build a launcher item from stored JSON data."""
        return cls(
            item_id=str(data.get("item_id") or data.get("id") or uuid4()),
            name=str(data.get("name", "Untitled Shortcut")),
            command=str(data.get("command", "")),
            item_type=str(data.get("item_type", "Command")),
            description=str(data.get("description", "")),
            icon=str(data.get("icon", "↗")),
            is_pinned=bool(data.get("is_pinned", False)),
            created_at=str(data.get("created_at", _now())),
            updated_at=str(data.get("updated_at", _now())),
            launch_count=int(data.get("launch_count", 0) or 0),
            last_launched_at=str(data.get("last_launched_at", "")),
        )

    def to_dict(self) -> dict:
        """Convert the launcher item to JSON-safe data."""
        return {
            "item_id": self.item_id,
            "name": self.name,
            "command": self.command,
            "item_type": self.item_type,
            "description": self.description,
            "icon": self.icon,
            "is_pinned": self.is_pinned,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "launch_count": self.launch_count,
            "last_launched_at": self.last_launched_at,
        }

    def touch(self) -> None:
        """Mark the item as updated."""
        self.updated_at = _now()

    def mark_launched(self) -> None:
        """Record one launch event."""
        self.launch_count += 1
        self.last_launched_at = _now()
        self.touch()
