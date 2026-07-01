"""Diagnostics and project health checks for Mason Command Center."""

from __future__ import annotations

import importlib
import platform
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

from app.config import APP_NAME, APP_VERSION, DATA_DIR


@dataclass(slots=True)
class DiagnosticResult:
    """Single health-check result."""

    name: str
    status: str
    detail: str

    def as_line(self) -> str:
        icon = "✓" if self.status == "PASS" else "!" if self.status == "WARN" else "✕"
        return f"{icon} [{self.status}] {self.name}: {self.detail}"


class DiagnosticsService:
    """Run lightweight checks without starting the graphical interface."""

    REQUIRED_DATA_DIRS = (
        "notes",
        "projects",
        "launcher",
        "settings",
        "ai",
        "backups",
    )

    REQUIRED_MODULES = (
        "customtkinter",
        "PIL",
        "psutil",
    )

    OPTIONAL_COMMANDS = (
        "git",
        "docker",
        "ollama",
    )

    @classmethod
    def run_all(cls) -> list[DiagnosticResult]:
        """Run all diagnostics and return structured results."""
        results: list[DiagnosticResult] = []
        results.extend(cls._check_python())
        results.extend(cls._check_modules())
        results.extend(cls._check_data_dirs())
        results.extend(cls._check_optional_commands())
        return results

    @staticmethod
    def _check_python() -> list[DiagnosticResult]:
        return [
            DiagnosticResult("Application", "PASS", f"{APP_NAME} v{APP_VERSION}"),
            DiagnosticResult("Python", "PASS", sys.version.split()[0]),
            DiagnosticResult("Platform", "PASS", platform.platform()),
        ]

    @classmethod
    def _check_modules(cls) -> list[DiagnosticResult]:
        results: list[DiagnosticResult] = []
        for module_name in cls.REQUIRED_MODULES:
            try:
                module = importlib.import_module(module_name)
                version = getattr(module, "__version__", "installed")
                results.append(DiagnosticResult(module_name, "PASS", str(version)))
            except ImportError as exc:
                results.append(DiagnosticResult(module_name, "FAIL", str(exc)))
        return results

    @classmethod
    def _check_data_dirs(cls) -> list[DiagnosticResult]:
        results: list[DiagnosticResult] = []
        for folder_name in cls.REQUIRED_DATA_DIRS:
            folder = Path(DATA_DIR) / folder_name
            try:
                folder.mkdir(parents=True, exist_ok=True)
                results.append(DiagnosticResult(f"data/{folder_name}", "PASS", str(folder)))
            except OSError as exc:
                results.append(DiagnosticResult(f"data/{folder_name}", "FAIL", str(exc)))
        return results

    @classmethod
    def _check_optional_commands(cls) -> list[DiagnosticResult]:
        results: list[DiagnosticResult] = []
        for command in cls.OPTIONAL_COMMANDS:
            location = shutil.which(command)
            if location:
                results.append(DiagnosticResult(command, "PASS", location))
            else:
                results.append(DiagnosticResult(command, "WARN", "not found on PATH"))
        return results
