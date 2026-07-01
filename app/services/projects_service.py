"""Local storage service for Mason Projects."""

from __future__ import annotations

import json
from pathlib import Path

from app.config import DATA_DIR
from app.models.project import Project


class ProjectsService:
    """Manages create/read/update/delete operations for local projects."""

    STATUSES = ["Idea", "Planning", "In Progress", "Testing", "Paused", "Completed"]

    def __init__(self, projects_file: Path | None = None) -> None:
        self.projects_dir = Path(DATA_DIR) / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.projects_file = projects_file or self.projects_dir / "projects.json"
        self.projects: list[Project] = self.load_projects()

        if not self.projects:
            self.projects = self._starter_projects()
            self.save_all()

    def load_projects(self) -> list[Project]:
        """Load projects from disk."""
        if not self.projects_file.exists():
            return []

        try:
            with self.projects_file.open("r", encoding="utf-8") as file:
                raw_projects = json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

        projects = [Project.from_dict(item) for item in raw_projects if isinstance(item, dict)]
        return self._sort_projects(projects)

    def save_all(self) -> None:
        """Persist all projects to disk."""
        with self.projects_file.open("w", encoding="utf-8") as file:
            json.dump([project.to_dict() for project in self.projects], file, indent=2)

    def all_projects(self) -> list[Project]:
        """Return all projects sorted for display."""
        self.projects = self._sort_projects(self.projects)
        return list(self.projects)

    def search(self, query: str, status_filter: str = "All") -> list[Project]:
        """Search projects by name, description, status, version, repo, path, or notes."""
        query = query.strip().lower()
        status_filter = status_filter.strip()

        results = []
        for project in self.projects:
            if status_filter != "All" and project.status != status_filter:
                continue

            haystack = " ".join(
                [
                    project.name,
                    project.status,
                    project.description,
                    project.version,
                    project.repository_url,
                    project.local_path,
                    project.notes,
                ]
            ).lower()
            if not query or query in haystack:
                results.append(project)

        return self._sort_projects(results)

    def create_project(self, name: str = "Untitled Project") -> Project:
        """Create and save a new project."""
        project = Project(
            name=name.strip() or "Untitled Project",
            description="New project workspace.",
            notes="Add roadmap notes, release goals, bugs, and links here.",
        )
        self.projects.append(project)
        self.save_all()
        return project

    def update_project(
        self,
        project_id: str,
        name: str,
        status: str,
        version: str,
        description: str,
        repository_url: str,
        local_path: str,
        notes: str,
        progress: int,
    ) -> Project | None:
        """Update an existing project and save it."""
        project = self.get_project(project_id)
        if project is None:
            return None

        project.name = name.strip() or "Untitled Project"
        project.status = status if status in self.STATUSES else "Planning"
        project.version = version.strip() or "0.1.0"
        project.description = description.strip()
        project.repository_url = repository_url.strip()
        project.local_path = local_path.strip()
        project.notes = notes
        project.progress = max(0, min(int(progress), 100))
        project.touch()
        self.save_all()
        return project

    def delete_project(self, project_id: str) -> None:
        """Delete a project by id."""
        self.projects = [project for project in self.projects if project.project_id != project_id]
        self.save_all()

    def toggle_pin(self, project_id: str) -> Project | None:
        """Pin or unpin a project."""
        project = self.get_project(project_id)
        if project is None:
            return None

        project.pinned = not project.pinned
        project.touch()
        self.save_all()
        return project

    def get_project(self, project_id: str) -> Project | None:
        """Find one project by id."""
        return next((project for project in self.projects if project.project_id == project_id), None)

    def summary_counts(self) -> dict[str, int]:
        """Return project counts by status."""
        counts = {status: 0 for status in self.STATUSES}
        for project in self.projects:
            counts[project.status] = counts.get(project.status, 0) + 1
        counts["Total"] = len(self.projects)
        return counts

    @staticmethod
    def _sort_projects(projects: list[Project]) -> list[Project]:
        return sorted(projects, key=lambda project: (not project.pinned, -project.updated_at.timestamp()))

    @staticmethod
    def _starter_projects() -> list[Project]:
        return [
            Project(
                name="Mason Command Center",
                status="In Progress",
                version="0.4.0",
                description="Daily developer dashboard for notes, projects, planning, AI chat, launchers, and system status.",
                repository_url="https://github.com/TripZeroLabs/Mason-Command-Center",
                local_path="~/Projects/Mason-Command-Center",
                notes="Phase 4 adds a real projects workspace while keeping the Hex Command UI frozen.",
                progress=40,
                pinned=True,
            ),
            Project(
                name="Mason Vault",
                status="Testing",
                version="1.0.2",
                description="Desktop file organization app and packaging reference for future Mason releases.",
                repository_url="https://github.com/TripZeroLabs/Mason-Organizer",
                local_path="~/Projects/Mason-Vault",
                notes="Use as a reference for PyInstaller packaging and GitHub release notes.",
                progress=85,
                pinned=True,
            ),
            Project(
                name="Homeschool OS",
                status="Planning",
                version="0.1.0",
                description="Future flagship homeschool planning, state compliance, curriculum, and AI tutor platform.",
                notes="Early concept only. Keep curriculum research and feature planning in Mason Notes.",
                progress=10,
            ),
        ]
