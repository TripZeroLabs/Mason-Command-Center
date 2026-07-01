"""Note data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4


@dataclass(slots=True)
class Note:
    """Represents a user-created note in Mason Notes."""

    title: str
    content: str = ""
    tags: list[str] = field(default_factory=list)
    pinned: bool = False
    note_id: str = field(default_factory=lambda: uuid4().hex)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def touch(self) -> None:
        """Update the modified timestamp."""
        self.updated_at = datetime.now()

    def to_dict(self) -> dict:
        """Convert the note into JSON-safe data."""
        return {
            "note_id": self.note_id,
            "title": self.title,
            "content": self.content,
            "tags": self.tags,
            "pinned": self.pinned,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Note":
        """Create a note from JSON data."""
        return cls(
            note_id=data.get("note_id") or uuid4().hex,
            title=data.get("title") or "Untitled Note",
            content=data.get("content") or "",
            tags=list(data.get("tags") or []),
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
