"""Sidebar navigation for Mason Command Center."""

from __future__ import annotations

from collections.abc import Callable

import customtkinter as ctk

from app.config import APP_VERSION
from app.services.theme_service import ThemeService
from app.widgets.hex_logo import MasonBrandBanner
from app.widgets.sidebar_button import SidebarButton


class Sidebar(ctk.CTkFrame):
    """Left navigation sidebar using the high-detail Hex Command theme."""

    def __init__(self, master: ctk.CTk, on_navigation: Callable[[str], None]) -> None:
        self.colors = ThemeService.colors()
        super().__init__(
            master,
            corner_radius=0,
            fg_color=self.colors["sidebar_bg"],
            border_width=1,
            border_color=self.colors["border_soft"],
        )

        self.on_navigation = on_navigation
        self.buttons: dict[str, SidebarButton] = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(9, weight=1)

        brand_wrap = ctk.CTkFrame(self, fg_color="transparent", height=132)
        brand_wrap.grid(row=0, column=0, padx=14, pady=(16, 18), sticky="ew")
        brand_wrap.grid_propagate(False)
        brand_wrap.grid_columnconfigure(0, weight=1)

        brand = MasonBrandBanner(brand_wrap, width=272, height=122)
        brand.grid(row=0, column=0, sticky="nsew")

        nav_items = [
            ("Home", "⌂", "Home"),
            ("Notes", "▤", "Notes"),
            ("Projects", "▱", "Projects"),
            ("Planner", "▦", "Planner"),
            ("AI Chat", "▣", "AI Chat"),
            ("Launcher", "↗", "Launcher"),
            ("System", "⌁", "System"),
            ("Settings", "⚙", "Settings"),
        ]

        for row, (view_name, icon, label) in enumerate(nav_items, start=1):
            button = SidebarButton(
                self,
                text=f"{icon}   {label}",
                command=lambda name=view_name: self.on_navigation(name),
            )
            button.grid(row=row, column=0, padx=22, pady=8, sticky="ew")
            self.buttons[view_name] = button

        status = ctk.CTkFrame(
            self,
            fg_color=self.colors["panel_bg"],
            border_width=1,
            border_color=self.colors["border"],
            corner_radius=16,
        )
        status.grid(row=10, column=0, padx=22, pady=(12, 14), sticky="ew")
        status.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            status,
            text="●",
            text_color=self.colors["green"],
            font=ctk.CTkFont(size=24, weight="bold"),
            width=34,
        ).grid(row=0, column=0, padx=(14, 4), pady=(14, 8), sticky="w")
        ctk.CTkLabel(
            status,
            text="All Systems\nOperational",
            text_color=self.colors["green"],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).grid(row=0, column=1, padx=(4, 12), pady=(14, 8), sticky="ew")
        ctk.CTkFrame(status, height=1, fg_color=self.colors["border_soft"]).grid(
            row=1, column=0, columnspan=2, padx=16, pady=(4, 10), sticky="ew"
        )
        ctk.CTkLabel(
            status,
            text=f"v{APP_VERSION}",
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=12),
        ).grid(row=2, column=0, columnspan=2, padx=16, pady=(0, 14), sticky="ew")

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=11, column=0, padx=22, pady=(0, 24), sticky="ew")
        footer.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            footer,
            text="TZ",
            text_color=self.colors["primary"],
            font=ctk.CTkFont(size=28, weight="bold"),
            width=42,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            footer,
            text="TripZero Labs",
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def set_active(self, active_view: str) -> None:
        """Update sidebar button states."""
        for view_name, button in self.buttons.items():
            button.set_active(view_name == active_view)
