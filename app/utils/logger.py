"""Small logging helper for Mason Command Center."""

from __future__ import annotations

import logging
from pathlib import Path

from app.config import DATA_DIR


def configure_logging() -> Path:
    """Configure file logging and return the active log path."""
    log_dir = Path(DATA_DIR) / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "mason-command-center.log"

    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    return log_file
