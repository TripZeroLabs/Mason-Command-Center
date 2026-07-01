"""Core application startup logic."""

from __future__ import annotations

import logging
import traceback
from tkinter import messagebox

import customtkinter as ctk

from app.config import COLOR_THEME, THEME_MODE
from app.services.diagnostics_service import DiagnosticsService
from app.ui.main_window import MainWindow
from app.ui.splash_screen import SplashScreen
from app.utils.logger import configure_logging


def run_app() -> None:
    """Configure CustomTkinter and start the main application loop."""
    log_file = configure_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting Mason Command Center")

    try:
        for result in DiagnosticsService.run_all():
            logger.info(result.as_line())

        ctk.set_appearance_mode(THEME_MODE)
        ctk.set_default_color_theme(COLOR_THEME)

        splash = SplashScreen()
        splash.run_startup_sequence()
        splash.destroy()

        app = MainWindow()
        app.mainloop()
    except Exception as exc:  # pragma: no cover - last-resort desktop crash handler
        logger.exception("Fatal startup error")
        print(traceback.format_exc())
        try:
            messagebox.showerror(
                "Mason Command Center",
                f"The app hit a startup error.\n\n{exc}\n\nLog file:\n{log_file}",
            )
        except Exception:
            pass
        raise
