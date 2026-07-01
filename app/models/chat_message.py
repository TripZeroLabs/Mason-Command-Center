"""Chat message model for Mason AI."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4


@dataclass
class ChatMessage:
    """Represents one saved Mason AI chat message."""

    role: str
    content: str
    source: str = "local"
    message_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        """Convert a chat message to JSON-safe data."""
        return {
            "message_id": self.message_id,
            "role": self.role,
            "content": self.content,
            "source": self.source,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ChatMessage":
        """Build a chat message from saved JSON data."""
        created_raw = data.get("created_at")
        try:
            created_at = datetime.fromisoformat(created_raw) if created_raw else datetime.now()
        except ValueError:
            created_at = datetime.now()

        return cls(
            message_id=data.get("message_id") or str(uuid4()),
            role=data.get("role", "assistant"),
            content=data.get("content", ""),
            source=data.get("source", "local"),
            created_at=created_at,
        )
