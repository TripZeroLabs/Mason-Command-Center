"""Application-wide configuration for Mason Command Center."""

from pathlib import Path

APP_NAME = "Mason Command Center"
APP_VERSION = "1.0.0"
APP_TAGLINE = "Hex Command developer workspace"
USER_DISPLAY_NAME = "Dylan"

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

WINDOW_WIDTH = 1560
WINDOW_HEIGHT = 980
WINDOW_MIN_WIDTH = 1280
WINDOW_MIN_HEIGHT = 760

SIDEBAR_WIDTH = 300

THEME_MODE = "dark"
COLOR_THEME = "blue"
