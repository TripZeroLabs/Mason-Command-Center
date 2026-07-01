"""Reusable Mason card widgets."""

from __future__ import annotations

import customtkinter as ctk

from app.services.theme_service import ThemeService


class Card(ctk.CTkFrame):
    """Reusable content card using the Mason Hex theme.

    The card header stays fixed while the card body scrolls. This prevents UI
    clipping on Linux/Windows scaling differences and gives us room to add more
    features without constantly resizing every panel.
    """

    def __init__(
        self,
        master,
        title: str,
        body: str = "",
        accent: str | None = None,
        icon: str = "",
        min_height: int | None = None,
    ) -> None:
        colors = ThemeService.colors()
        super().__init__(
            master,
            corner_radius=18,
            fg_color=colors["card_bg"],
            border_width=1,
            border_color=accent or colors["border"],
        )

        self.colors = colors
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        if min_height:
            self.configure(height=min_height)
            self.grid_propagate(False)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(18, 8), sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        if icon:
            icon_label = ctk.CTkLabel(
                header,
                text=icon,
                text_color=accent or colors["primary"],
                font=ctk.CTkFont(size=24, weight="bold"),
                width=32,
            )
            icon_label.grid(row=0, column=0, padx=(0, 10), sticky="w")
            title_column = 1
        else:
            title_column = 0

        self.title_label = ctk.CTkLabel(
            header,
            text=title.upper(),
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=colors["text"],
            anchor="w",
        )
        self.title_label.grid(row=0, column=title_column, sticky="ew")

        self.menu_label = ctk.CTkLabel(
            header,
            text="•••",
            text_color=colors["text_muted"],
            font=ctk.CTkFont(size=16, weight="bold"),
            width=36,
        )
        self.menu_label.grid(row=0, column=2, sticky="e")

        self.content = ctk.CTkScrollableFrame(
            self,
            corner_radius=0,
            fg_color="transparent",
            scrollbar_button_color=colors["border"],
            scrollbar_button_hover_color=colors["primary_dim"],
        )
        self.content.grid(row=1, column=0, padx=0, pady=(0, 10), sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)

        self.body_label = ctk.CTkLabel(
            self.content,
            text=body,
            text_color=colors["text_soft"],
            anchor="nw",
            wraplength=420,
            font=ctk.CTkFont(size=14),
        )
        if body:
            self.body_label.grid(row=0, column=0, padx=22, pady=(6, 20), sticky="nsew")
