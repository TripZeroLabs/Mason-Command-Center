"""Project data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4


@dataclass(slots=True)
class Project:
    """Represents a tracked TripZero Labs project."""

    name: str
    status: str = "Planning"
    description: str = ""
    version: str = "0.1.0"
    repository_url: str = ""
    local_path: str = ""
    notes: str = ""
    progress: int = 0
    pinned: bool = False
    project_id: str = field(default_factory=lambda: uuid4().hex)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def touch(self) -> None:
        """Update the modified timestamp."""
        self.updated_at = datetime.now()

    def to_dict(self) -> dict:
        """Convert the project into JSON-safe data."""
        return {
            "project_id": self.project_id,
            "name": self.name,
            "status": self.status,
            "description": self.description,
            "version": self.version,
            "repository_url": self.repository_url,
            "local_path": self.local_path,
            "notes": self.notes,
            "progress": self.progress,
            "pinned": self.pinned,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """Create a project from saved JSON data."""
        return cls(
            project_id=data.get("project_id") or uuid4().hex,
            name=data.get("name") or "Untitled Project",
            status=data.get("status") or "Planning",
            description=data.get("description") or "",
            version=data.get("version") or "0.1.0",
            repository_url=data.get("repository_url") or "",
            local_path=data.get("local_path") or "",
            notes=data.get("notes") or "",
            progress=_safe_progress(data.get("progress", 0)),
            pinned=bool(data.get("pinned", False)),
            created_at=_parse_datetime(data.get("created_at")),
            updated_at=_parse_datetime(data.get("updated_at")),
        )


def _parse_datetime(value: str | None) -> datetime:
    """Parse a saved timestamp safely."""
    if not value:
        return datetime.now()

    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return datetime.now()


def _safe_progress(value: object) -> int:
    """Clamp saved progress into the 0-100 range."""
    try:
        progress = int(value)
    except (TypeError, ValueError):
        return 0
    return max(0, min(progress, 100))
