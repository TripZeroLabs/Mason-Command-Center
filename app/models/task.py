"""
Task data model.
"""

from dataclasses import dataclass


@dataclass
class Task:
    """Represents a planner task."""

    title: str
    status: str = "Ideas"
    notes: str = ""
