"""Planner view."""

from __future__ import annotations

import customtkinter as ctk

from app.views.base_view import BaseView


class PlannerView(BaseView):
    """Planner page placeholder."""

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title="Planner",
            subtitle="Organize tasks, milestones, and development sessions.",
        )

        self.body.grid_columnconfigure((0, 1, 2), weight=1)
        self.body.grid_rowconfigure(0, weight=1)

        columns = ["Ideas", "In Progress", "Completed"]
        accents = [self.colors["warning"], self.colors["cyan"], self.colors["success"]]

        for col, title in enumerate(columns):
            frame = ctk.CTkFrame(
                self.body,
                corner_radius=16,
                fg_color=self.colors["card_bg"],
                border_width=1,
                border_color=accents[col],
            )
            frame.grid(row=1, column=col, padx=12, pady=20, sticky="nsew")
            frame.grid_columnconfigure(0, weight=1)
            frame.grid_rowconfigure(1, weight=1)

            label = ctk.CTkLabel(
                frame,
                text=title,
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color=self.colors["text"],
            )
            label.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")

            box = ctk.CTkTextbox(
                frame,
                height=300,
                corner_radius=12,
                fg_color=self.colors["app_bg"],
                border_width=1,
                border_color=self.colors["border"],
                text_color=self.colors["text_muted"],
            )
            box.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")
            box.insert("1.0", "Add tasks here in a future phase.")
            box.configure(state="disabled")
