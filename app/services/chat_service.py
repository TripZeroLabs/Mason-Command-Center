"""Persistent chat history service for Mason AI."""

from __future__ import annotations

import json
from pathlib import Path

from app.config import DATA_DIR
from app.models.chat_message import ChatMessage


class ChatService:
    """Stores and loads Mason AI chat history locally."""

    def __init__(self, chat_file: Path | None = None) -> None:
        self.chat_dir = Path(DATA_DIR) / "ai"
        self.chat_dir.mkdir(parents=True, exist_ok=True)
        self.chat_file = chat_file or self.chat_dir / "chat_history.json"
        self.messages: list[ChatMessage] = self.load_messages()

    def load_messages(self) -> list[ChatMessage]:
        """Load chat history from disk."""
        if not self.chat_file.exists():
            return []

        try:
            with self.chat_file.open("r", encoding="utf-8") as file:
                raw_messages = json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

        return [ChatMessage.from_dict(item) for item in raw_messages if isinstance(item, dict)]

    def save_all(self) -> None:
        """Persist chat history to disk."""
        with self.chat_file.open("w", encoding="utf-8") as file:
            json.dump([message.to_dict() for message in self.messages], file, indent=2)

    def add_user_message(self, content: str) -> ChatMessage:
        """Save a user message."""
        message = ChatMessage(role="user", content=content.strip(), source="Dylan")
        self.messages.append(message)
        self.save_all()
        return message

    def add_assistant_message(self, content: str, source: str) -> ChatMessage:
        """Save an assistant message."""
        message = ChatMessage(role="assistant", content=content.strip(), source=source)
        self.messages.append(message)
        self.save_all()
        return message

    def recent_messages(self, limit: int = 12) -> list[ChatMessage]:
        """Return the most recent chat messages."""
        return self.messages[-limit:]

    def clear(self) -> None:
        """Clear all saved chat history."""
        self.messages = []
        self.save_all()
