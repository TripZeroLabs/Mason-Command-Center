"""Mason theme service."""

from __future__ import annotations

import json
from pathlib import Path

from app.config import ASSETS_DIR


class ThemeService:
    """Loads and exposes the Mason Hex dark theme."""

    _theme_cache: dict | None = None

    @classmethod
    def load_theme(cls) -> dict:
        """Load the theme JSON once and return it."""
        if cls._theme_cache is None:
            theme_path = Path(ASSETS_DIR) / "themes" / "mason_hex_dark.json"
            with theme_path.open("r", encoding="utf-8") as theme_file:
                cls._theme_cache = json.load(theme_file)

        return cls._theme_cache

    @classmethod
    def colors(cls) -> dict[str, str]:
        """Return the current Mason theme color palette."""
        return cls.load_theme()["colors"]

    @classmethod
    def color(cls, key: str) -> str:
        """Return one named theme color."""
        return cls.colors()[key]
