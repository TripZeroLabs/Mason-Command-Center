"""AI service layer for Mason Command Center.

Phase 5 turns the AI panel into a real local-first assistant. It uses Ollama
when available, keeps clean fallback behavior when it is not, and can include
small local context summaries from Mason Notes and Mason Projects.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from app.services.notes_service import NotesService
from app.services.projects_service import ProjectsService


@dataclass(frozen=True)
class AIResponse:
    """Represents a chatbot response."""

    text: str
    source: str = "local"


class AIService:
    """Simple service for local AI chat integration."""

    OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
    OLLAMA_TAGS_URL = "http://localhost:11434/api/tags"
    DEFAULT_MODEL = "llama3.2"

    @classmethod
    def available_models(cls) -> list[str]:
        """Return installed Ollama model names, or starter names if Ollama is offline."""
        try:
            with urllib.request.urlopen(cls.OLLAMA_TAGS_URL, timeout=3) as response:
                data = json.loads(response.read().decode("utf-8"))
            models = [item.get("name", "") for item in data.get("models", [])]
            models = [model for model in models if model]
            return models or [cls.DEFAULT_MODEL]
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            return [cls.DEFAULT_MODEL, "mistral", "codellama"]

    @classmethod
    def ollama_status(cls) -> tuple[bool, str]:
        """Return whether Ollama is reachable and a human-readable status."""
        try:
            with urllib.request.urlopen(cls.OLLAMA_TAGS_URL, timeout=3) as response:
                data = json.loads(response.read().decode("utf-8"))
            models = data.get("models", [])
            if models:
                return True, f"Ollama online · {len(models)} model(s)"
            return True, "Ollama online · no models found"
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            return False, "Offline fallback · start Ollama to enable local AI"

    @classmethod
    def ask(
        cls,
        prompt: str,
        model: str = DEFAULT_MODEL,
        include_workspace_context: bool = True,
        history: list[tuple[str, str]] | None = None,
    ) -> AIResponse:
        """Send a prompt to local Ollama, falling back gracefully if unavailable."""
        clean_prompt = prompt.strip()
        if not clean_prompt:
            return AIResponse("Ask me something about your projects, notes, code, or plans.")

        full_prompt = cls._build_prompt(clean_prompt, include_workspace_context, history or [])
        payload = {
            "model": model.strip() or cls.DEFAULT_MODEL,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.5,
                "num_predict": 900,
            },
        }

        try:
            request = urllib.request.Request(
                cls.OLLAMA_GENERATE_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=45) as response:
                data = json.loads(response.read().decode("utf-8"))
                answer = data.get("response", "").strip()
                if answer:
                    return AIResponse(answer, source=f"Ollama / {payload['model']}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            pass

        return AIResponse(cls._offline_reply(clean_prompt), source="Offline fallback")

    @classmethod
    def _build_prompt(
        cls,
        prompt: str,
        include_workspace_context: bool,
        history: list[tuple[str, str]],
    ) -> str:
        """Build the final prompt sent to the local model."""
        system = (
            "You are Mason, a focused local AI assistant inside Mason Command Center. "
            "Help Dylan plan projects, understand code, organize notes, and make practical development decisions. "
            "Keep answers clear, direct, and useful. When giving commands, prefer Ubuntu/Linux terminal commands unless asked otherwise."
        )

        parts = [f"SYSTEM:\n{system}"]

        if include_workspace_context:
            context = cls._workspace_context()
            if context:
                parts.append(f"LOCAL WORKSPACE CONTEXT:\n{context}")

        if history:
            short_history = []
            for role, content in history[-8:]:
                label = "USER" if role == "user" else "MASON"
                short_history.append(f"{label}: {content[:600]}")
            parts.append("RECENT CHAT:\n" + "\n".join(short_history))

        parts.append(f"USER:\n{prompt}\n\nMASON:")
        return "\n\n".join(parts)

    @staticmethod
    def _workspace_context() -> str:
        """Create a compact context summary from local notes and projects."""
        lines: list[str] = []

        try:
            notes = NotesService().all_notes()[:5]
            if notes:
                lines.append("Recent notes:")
                for note in notes:
                    tags = ", ".join(note.tags) if note.tags else "no tags"
                    preview = note.content.replace("\n", " ")[:180]
                    lines.append(f"- {note.title} [{tags}]: {preview}")
        except Exception:
            pass

        try:
            projects = ProjectsService().all_projects()[:5]
            if projects:
                lines.append("Active projects:")
                for project in projects:
                    lines.append(
                        f"- {project.name}: {project.status}, v{project.version}, "
                        f"{project.progress}% complete. {project.description[:160]}"
                    )
        except Exception:
            pass

        return "\n".join(lines)

    @staticmethod
    def _offline_reply(prompt: str) -> str:
        """Return a useful offline response when Ollama is unavailable."""
        return (
            "I could not reach Ollama yet, so I am running in offline fallback mode.\n\n"
            "To enable local AI on Ubuntu:\n"
            "1. Open a terminal.\n"
            "2. Run: ollama serve\n"
            "3. In another terminal, run: ollama pull llama3.2\n"
            "4. Reopen Mason Command Center and ask again.\n\n"
            f"Your message was saved: {prompt}"
        )
