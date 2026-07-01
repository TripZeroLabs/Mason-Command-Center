"""Main application window for Mason Command Center."""

from __future__ import annotations

import customtkinter as ctk

from app.config import (
    APP_NAME,
    APP_VERSION,
    SIDEBAR_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_MIN_HEIGHT,
    WINDOW_MIN_WIDTH,
    WINDOW_WIDTH,
)
from app.services.theme_service import ThemeService
from app.ui.sidebar import Sidebar
from app.views.ai_chat_view import AIChatView
from app.views.home_view import HomeView
from app.views.launcher_view import LauncherView
from app.views.notes_view import NotesView
from app.views.planner_view import PlannerView
from app.views.projects_view import ProjectsView
from app.views.settings_view import SettingsView
from app.views.system_view import SystemView


class MainWindow(ctk.CTk):
    """Main desktop window that controls navigation between views."""

    def __init__(self) -> None:
        super().__init__()

        self.colors = ThemeService.colors()

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.configure(fg_color=self.colors["app_bg"])

        self.grid_columnconfigure(0, minsize=SIDEBAR_WIDTH)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, on_navigation=self.show_view)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.content_frame = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=self.colors["content_bg"],
        )
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.views: dict[str, ctk.CTkFrame] = {}
        self._create_views()
        self.show_view("Home")

    def _create_views(self) -> None:
        """Create all app views once and store them for navigation."""
        view_classes = {
            "Home": HomeView,
            "Notes": NotesView,
            "Projects": ProjectsView,
            "Planner": PlannerView,
            "Launcher": LauncherView,
            "System": SystemView,
            "AI Chat": AIChatView,
            "Settings": SettingsView,
        }

        for name, view_class in view_classes.items():
            view = view_class(self.content_frame)
            view.grid(row=0, column=0, sticky="nsew")
            self.views[name] = view

    def show_view(self, view_name: str) -> None:
        """Bring the selected view to the front."""
        view = self.views.get(view_name)

        if view is None:
            raise ValueError(f"Unknown view: {view_name}")

        view.tkraise()
        self.sidebar.set_active(view_name)
