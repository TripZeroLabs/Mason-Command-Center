"""Sidebar button widget."""

from __future__ import annotations

import customtkinter as ctk

from app.services.theme_service import ThemeService


class SidebarButton(ctk.CTkButton):
    """Navigation button with active and inactive states."""

    def __init__(self, master, text: str, command) -> None:
        self.colors = ThemeService.colors()
        super().__init__(
            master,
            text=text,
            command=command,
            height=58,
            corner_radius=10,
            anchor="w",
            font=ctk.CTkFont(size=16),
            fg_color="transparent",
            hover_color=self.colors["primary_dim"],
            text_color=self.colors["text_soft"],
            border_width=0,
        )

    def set_active(self, active: bool) -> None:
        """Apply active/inactive visual state."""
        if active:
            self.configure(
                fg_color=self.colors["primary_dim"],
                hover_color=self.colors["primary_hover"],
                text_color=self.colors["text"],
                border_width=1,
                border_color=self.colors["primary"],
            )
        else:
            self.configure(
                fg_color="transparent",
                hover_color=self.colors["primary_dim"],
                text_color=self.colors["text_soft"],
                border_width=0,
            )
