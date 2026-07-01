"""Local storage service for Mason Notes."""

from __future__ import annotations

import json
from pathlib import Path

from app.config import DATA_DIR
from app.models.note import Note


class NotesService:
    """Manages create/read/update/delete operations for local notes."""

    def __init__(self, notes_file: Path | None = None) -> None:
        self.notes_dir = Path(DATA_DIR) / "notes"
        self.notes_dir.mkdir(parents=True, exist_ok=True)
        self.notes_file = notes_file or self.notes_dir / "notes.json"
        self.notes: list[Note] = self.load_notes()

        if not self.notes:
            self.notes = self._starter_notes()
            self.save_all()

    def load_notes(self) -> list[Note]:
        """Load notes from disk."""
        if not self.notes_file.exists():
            return []

        try:
            with self.notes_file.open("r", encoding="utf-8") as file:
                raw_notes = json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

        notes = [Note.from_dict(item) for item in raw_notes if isinstance(item, dict)]
        return self._sort_notes(notes)

    def save_all(self) -> None:
        """Persist all notes to disk."""
        with self.notes_file.open("w", encoding="utf-8") as file:
            json.dump([note.to_dict() for note in self.notes], file, indent=2)

    def all_notes(self) -> list[Note]:
        """Return all notes sorted for display."""
        self.notes = self._sort_notes(self.notes)
        return list(self.notes)

    def search(self, query: str) -> list[Note]:
        """Search notes by title, body, or tags."""
        query = query.strip().lower()
        if not query:
            return self.all_notes()

        results = []
        for note in self.notes:
            haystack = " ".join([note.title, note.content, " ".join(note.tags)]).lower()
            if query in haystack:
                results.append(note)

        return self._sort_notes(results)

    def create_note(self, title: str = "Untitled Note", content: str = "") -> Note:
        """Create and save a new note."""
        note = Note(title=title.strip() or "Untitled Note", content=content)
        self.notes.append(note)
        self.save_all()
        return note

    def update_note(self, note_id: str, title: str, content: str, tags: list[str] | None = None) -> Note | None:
        """Update an existing note and save it."""
        note = self.get_note(note_id)
        if note is None:
            return None

        note.title = title.strip() or "Untitled Note"
        note.content = content
        if tags is not None:
            note.tags = [tag.strip() for tag in tags if tag.strip()]
        note.touch()
        self.save_all()
        return note

    def delete_note(self, note_id: str) -> None:
        """Delete a note by id."""
        self.notes = [note for note in self.notes if note.note_id != note_id]
        self.save_all()

    def toggle_pin(self, note_id: str) -> Note | None:
        """Pin or unpin a note."""
        note = self.get_note(note_id)
        if note is None:
            return None

        note.pinned = not note.pinned
        note.touch()
        self.save_all()
        return note

    def get_note(self, note_id: str) -> Note | None:
        """Find one note by id."""
        return next((note for note in self.notes if note.note_id == note_id), None)

    @staticmethod
    def _sort_notes(notes: list[Note]) -> list[Note]:
        return sorted(notes, key=lambda note: (not note.pinned, -note.updated_at.timestamp()))

    @staticmethod
    def _starter_notes() -> list[Note]:
        return [
            Note(
                title="Mason Command Center Ideas",
                content=(
                    "# Mason Command Center Ideas\n\n"
                    "- Build Mason Notes\n"
                    "- Connect notes to projects\n"
                    "- Add local AI summaries\n"
                    "- Add launcher buttons for daily tools\n"
                ),
                tags=["mason", "ideas"],
                pinned=True,
            ),
            Note(
                title="TripZero Labs Roadmap",
                content=(
                    "# TripZero Labs Roadmap\n\n"
                    "## Current focus\n"
                    "- Mason Vault\n"
                    "- Mason Command Center\n"
                    "- Homeschool OS planning\n"
                ),
                tags=["tripzero", "roadmap"],
            ),
        ]
