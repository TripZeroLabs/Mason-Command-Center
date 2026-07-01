"""Base classes for application views."""

from __future__ import annotations

import customtkinter as ctk

from app.services.theme_service import ThemeService


class BaseView(ctk.CTkFrame):
    """Base frame used by all main application pages."""

    def __init__(self, master, title: str, subtitle: str) -> None:
        self.colors = ThemeService.colors()
        super().__init__(master, corner_radius=0, fg_color=self.colors["content_bg"])

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        topbar = ctk.CTkFrame(self, height=86, fg_color=self.colors["app_bg"], corner_radius=0)
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.grid_columnconfigure(0, weight=1)
        topbar.grid_propagate(False)

        search = ctk.CTkEntry(
            topbar,
            width=290,
            height=42,
            corner_radius=12,
            placeholder_text="Search anything...",
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=14),
        )
        search.grid(row=0, column=1, padx=(0, 22), pady=20, sticky="e")

        bell = ctk.CTkLabel(
            topbar,
            text="◔ ²",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.colors["text_soft"],
            width=44,
        )
        bell.grid(row=0, column=2, padx=(0, 12), sticky="e")

        terminal = ctk.CTkButton(
            topbar,
            text=">_",
            width=54,
            height=42,
            corner_radius=10,
            fg_color=self.colors["panel_bg"],
            hover_color=self.colors["primary_dim"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        terminal.grid(row=0, column=3, padx=(0, 20), sticky="e")

        profile = ctk.CTkFrame(topbar, fg_color="transparent")
        profile.grid(row=0, column=4, padx=(0, 30), sticky="e")
        avatar = ctk.CTkLabel(
            profile,
            text="D",
            width=44,
            height=44,
            corner_radius=22,
            fg_color=self.colors["primary_dim"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        avatar.grid(row=0, column=0, padx=(0, 10))
        ctk.CTkLabel(
            profile,
            text="Dylan  ⌄",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.colors["text"],
        ).grid(row=0, column=1)

        self.body = ctk.CTkScrollableFrame(
            self,
            corner_radius=0,
            fg_color=self.colors["content_bg"],
            scrollbar_button_color=self.colors["border_soft"],
            scrollbar_button_hover_color=self.colors["primary_dim"],
        )
        self.body.grid(row=1, column=0, sticky="nsew")
        self.body.grid_columnconfigure(0, weight=1)

        self.header = ctk.CTkFrame(self.body, fg_color="transparent")
        self.header.grid(row=0, column=0, padx=44, pady=(38, 26), sticky="ew")
        self.header.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            self.header,
            text=title,
            font=ctk.CTkFont(size=34, weight="bold"),
            text_color=self.colors["text"],
            anchor="w",
        )
        self.page_title.grid(row=0, column=0, sticky="ew")

        self.page_subtitle = ctk.CTkLabel(
            self.header,
            text=subtitle,
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=16),
            anchor="w",
        )
        self.page_subtitle.grid(row=1, column=0, pady=(8, 0), sticky="ew")
