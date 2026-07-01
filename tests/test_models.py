"""Basic model serialization tests."""

from app.models.note import Note
from app.models.project import Project


def test_note_round_trip():
    note = Note(title="Test", body="Body", tags=["phase9"])
    loaded = Note.from_dict(note.to_dict())
    assert loaded.title == "Test"
    assert loaded.tags == ["phase9"]


def test_project_round_trip():
    project = Project(name="Mason", status="In Progress", progress=50)
    loaded = Project.from_dict(project.to_dict())
    assert loaded.name == "Mason"
    assert loaded.progress == 50
