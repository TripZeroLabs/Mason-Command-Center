"""Launcher view for Mason Command Center."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from app.models.launcher_item import LauncherItem
from app.services.launcher_service import LauncherService
from app.views.base_view import BaseView
from app.widgets.card import Card


class LauncherView(BaseView):
    """Quick-launch workspace for tools, links, commands, and folders."""

    TYPES = ["Command", "URL", "Folder"]
    FILTERS = ["All", "Command", "URL", "Folder"]

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title="Launcher",
            subtitle="Launch tools, links, commands, and project folders from one place.",
        )

        self.selected_item: LauncherItem | None = None
        self.search_var = ctk.StringVar()
        self.filter_var = ctk.StringVar(value="All")
        self.name_var = ctk.StringVar()
        self.type_var = ctk.StringVar(value="Command")
        self.icon_var = ctk.StringVar(value="↗")
        self.command_var = ctk.StringVar()
        self.description_var = ctk.StringVar()
        self.pinned_var = ctk.BooleanVar(value=False)
        self.status_var = ctk.StringVar(value="Ready.")

        self.body.grid_columnconfigure(0, weight=3)
        self.body.grid_columnconfigure(1, weight=2)

        self._build_toolbar()
        self._build_shortcuts_panel()
        self._build_editor_panel()
        self._build_status_panel()
        self.refresh_items()

    def _build_toolbar(self) -> None:
        """Create search and filter controls."""
        toolbar = ctk.CTkFrame(self.body, fg_color="transparent")
        toolbar.grid(row=1, column=0, columnspan=2, padx=44, pady=(0, 16), sticky="ew")
        toolbar.grid_columnconfigure(0, weight=1)

        search = ctk.CTkEntry(
            toolbar,
            textvariable=self.search_var,
            height=44,
            corner_radius=14,
            placeholder_text="Search shortcuts...",
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=14),
        )
        search.grid(row=0, column=0, sticky="ew")
        search.bind("<KeyRelease>", lambda _event: self.refresh_items())

        ctk.CTkComboBox(
            toolbar,
            values=self.FILTERS,
            variable=self.filter_var,
            width=150,
            height=44,
            corner_radius=14,
            command=lambda _value: self.refresh_items(),
            fg_color=self.colors["input_bg"],
            button_color=self.colors["primary_dim"],
            button_hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            dropdown_fg_color=self.colors["panel_bg"],
            dropdown_text_color=self.colors["text"],
        ).grid(row=0, column=1, padx=(14, 0), sticky="e")

        ctk.CTkButton(
            toolbar,
            text="+ New Shortcut",
            width=160,
            height=44,
            corner_radius=14,
            command=self.new_item,
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=2, padx=(14, 0), sticky="e")

    def _build_shortcuts_panel(self) -> None:
        self.shortcuts_card = Card(
            self.body,
            title="Quick Shortcuts",
            icon="↗",
            accent=self.colors["primary"],
            min_height=620,
        )
        self.shortcuts_card.grid(row=2, column=0, padx=(44, 14), pady=(0, 24), sticky="nsew")
        self.shortcuts_card.content.grid_columnconfigure(0, weight=1)
        self.shortcuts_container = ctk.CTkFrame(self.shortcuts_card.content, fg_color="transparent")
        self.shortcuts_container.grid(row=0, column=0, padx=18, pady=(8, 18), sticky="nsew")
        self.shortcuts_container.grid_columnconfigure(0, weight=1)

    def _build_editor_panel(self) -> None:
        self.editor_card = Card(
            self.body,
            title="Shortcut Editor",
            icon="▣",
            accent=self.colors["cyan"],
            min_height=620,
        )
        self.editor_card.grid(row=2, column=1, padx=(14, 44), pady=(0, 24), sticky="nsew")
        self.editor_card.content.grid_columnconfigure(0, weight=1)

        form = ctk.CTkFrame(self.editor_card.content, fg_color="transparent")
        form.grid(row=0, column=0, padx=22, pady=(8, 20), sticky="nsew")
        form.grid_columnconfigure(0, weight=1)

        self._field_label(form, "Name", 0)
        self.name_entry = self._entry(form, self.name_var, "VS Code, GitHub, Project Folder...", 1)

        type_row = ctk.CTkFrame(form, fg_color="transparent")
        type_row.grid(row=2, column=0, pady=(16, 0), sticky="ew")
        type_row.grid_columnconfigure((0, 1), weight=1)

        type_wrap = ctk.CTkFrame(type_row, fg_color="transparent")
        type_wrap.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        type_wrap.grid_columnconfigure(0, weight=1)
        self._field_label(type_wrap, "Type", 0)
        ctk.CTkComboBox(
            type_wrap,
            values=self.TYPES,
            variable=self.type_var,
            height=42,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            button_color=self.colors["primary_dim"],
            button_hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            dropdown_fg_color=self.colors["panel_bg"],
            dropdown_text_color=self.colors["text"],
        ).grid(row=1, column=0, sticky="ew")

        icon_wrap = ctk.CTkFrame(type_row, fg_color="transparent")
        icon_wrap.grid(row=0, column=1, padx=(8, 0), sticky="ew")
        icon_wrap.grid_columnconfigure(0, weight=1)
        self._field_label(icon_wrap, "Icon", 0)
        self._entry(icon_wrap, self.icon_var, "↗", 1)

        self._field_label(form, "Command / URL / Folder", 3, pady=(16, 6))
        command_row = ctk.CTkFrame(form, fg_color="transparent")
        command_row.grid(row=4, column=0, sticky="ew")
        command_row.grid_columnconfigure(0, weight=1)
        self.command_entry = ctk.CTkEntry(
            command_row,
            textvariable=self.command_var,
            height=42,
            corner_radius=12,
            placeholder_text="code .  |  https://github.com  |  /home/tripzero/Projects",
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=13),
        )
        self.command_entry.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            command_row,
            text="Browse",
            width=86,
            height=42,
            corner_radius=12,
            command=self.browse_folder,
            fg_color=self.colors["panel_bg"],
            hover_color=self.colors["primary_dim"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
        ).grid(row=0, column=1, padx=(10, 0), sticky="e")

        self._field_label(form, "Description", 5, pady=(16, 6))
        self.description_entry = self._entry(form, self.description_var, "What does this shortcut open?", 6)

        ctk.CTkCheckBox(
            form,
            text="Pin this shortcut",
            variable=self.pinned_var,
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=7, column=0, pady=(18, 8), sticky="w")

        button_row = ctk.CTkFrame(form, fg_color="transparent")
        button_row.grid(row=8, column=0, pady=(16, 0), sticky="ew")
        button_row.grid_columnconfigure((0, 1, 2), weight=1)

        self.save_button = self._action_button(button_row, "Save", self.save_item, self.colors["primary"])
        self.save_button.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        self.launch_button = self._action_button(button_row, "Launch", self.launch_selected, self.colors["cyan"])
        self.launch_button.grid(row=0, column=1, padx=8, sticky="ew")
        self.delete_button = self._action_button(button_row, "Delete", self.delete_selected, self.colors["error"])
        self.delete_button.grid(row=0, column=2, padx=(8, 0), sticky="ew")

        helper = ctk.CTkLabel(
            form,
            text=(
                "Examples:\n"
                "• Command: code .\n"
                "• URL: https://github.com/TripZeroLabs\n"
                "• Folder: /home/tripzero/Projects"
            ),
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=13),
            anchor="w",
        )
        helper.grid(row=9, column=0, pady=(24, 0), sticky="ew")

    def _build_status_panel(self) -> None:
        status = ctk.CTkFrame(self.body, fg_color="transparent")
        status.grid(row=3, column=0, columnspan=2, padx=44, pady=(0, 36), sticky="ew")
        status.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            status,
            textvariable=self.status_var,
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=14),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")

    def _field_label(self, master, text: str, row: int, pady: tuple[int, int] = (0, 6)) -> None:
        ctk.CTkLabel(
            master,
            text=text.upper(),
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).grid(row=row, column=0, pady=pady, sticky="ew")

    def _entry(self, master, variable: ctk.StringVar, placeholder: str, row: int) -> ctk.CTkEntry:
        entry = ctk.CTkEntry(
            master,
            textvariable=variable,
            height=42,
            corner_radius=12,
            placeholder_text=placeholder,
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=13),
        )
        entry.grid(row=row, column=0, sticky="ew")
        return entry

    def _action_button(self, master, text: str, command, color: str) -> ctk.CTkButton:
        return ctk.CTkButton(
            master,
            text=text,
            height=42,
            corner_radius=12,
            command=command,
            fg_color=color,
            hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=14, weight="bold"),
        )

    def refresh_items(self) -> None:
        """Refresh shortcut cards from storage."""
        for child in self.shortcuts_container.winfo_children():
            child.destroy()

        query = self.search_var.get()
        item_type = self.filter_var.get()
        items = LauncherService.search_items(query=query, item_type=item_type)

        if not items:
            ctk.CTkLabel(
                self.shortcuts_container,
                text="No shortcuts found. Create one to get started.",
                text_color=self.colors["text_muted"],
                font=ctk.CTkFont(size=15),
            ).grid(row=0, column=0, padx=12, pady=30, sticky="ew")
            return

        for row, item in enumerate(items):
            self._shortcut_row(item, row)

    def _shortcut_row(self, item: LauncherItem, row: int) -> None:
        selected = self.selected_item is not None and self.selected_item.item_id == item.item_id
        frame = ctk.CTkFrame(
            self.shortcuts_container,
            corner_radius=16,
            fg_color=self.colors["panel_bg"] if selected else self.colors["input_bg"],
            border_width=1,
            border_color=self.colors["primary"] if selected else self.colors["border_soft"],
        )
        frame.grid(row=row, column=0, padx=2, pady=7, sticky="ew")
        frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            frame,
            text=item.icon[:3],
            width=48,
            height=48,
            corner_radius=14,
            fg_color=self.colors["primary_dim"] if item.is_pinned else self.colors["card_bg"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=17, weight="bold"),
        ).grid(row=0, column=0, rowspan=2, padx=14, pady=12, sticky="w")

        pin = "  ★" if item.is_pinned else ""
        ctk.CTkLabel(
            frame,
            text=f"{item.name}{pin}",
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=0, column=1, padx=(0, 8), pady=(13, 0), sticky="ew")

        detail = f"{item.item_type} • {item.description or item.command}"
        ctk.CTkLabel(
            frame,
            text=detail,
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=13),
            anchor="w",
        ).grid(row=1, column=1, padx=(0, 8), pady=(2, 14), sticky="ew")

        ctk.CTkButton(
            frame,
            text="Open",
            width=74,
            height=36,
            corner_radius=12,
            command=lambda item_id=item.item_id: self.launch_item(item_id),
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=2, rowspan=2, padx=(4, 8), pady=12, sticky="e")

        ctk.CTkButton(
            frame,
            text="Edit",
            width=66,
            height=36,
            corner_radius=12,
            command=lambda shortcut=item: self.select_item(shortcut),
            fg_color=self.colors["card_bg"],
            hover_color=self.colors["primary_dim"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=3, rowspan=2, padx=(0, 14), pady=12, sticky="e")

    def select_item(self, item: LauncherItem) -> None:
        self.selected_item = item
        self.name_var.set(item.name)
        self.type_var.set(item.item_type)
        self.icon_var.set(item.icon)
        self.command_var.set(item.command)
        self.description_var.set(item.description)
        self.pinned_var.set(item.is_pinned)
        self.status_var.set(f"Editing shortcut: {item.name}")
        self.refresh_items()

    def new_item(self) -> None:
        self.selected_item = None
        self.name_var.set("")
        self.type_var.set("Command")
        self.icon_var.set("↗")
        self.command_var.set("")
        self.description_var.set("")
        self.pinned_var.set(False)
        self.status_var.set("Creating a new shortcut.")
        self.refresh_items()
        self.name_entry.focus_set()

    def save_item(self) -> None:
        name = self.name_var.get().strip()
        command = self.command_var.get().strip()

        if not name:
            self.status_var.set("Shortcut name is required.")
            return

        if not command:
            self.status_var.set("Command, URL, or folder path is required.")
            return

        item = self.selected_item or LauncherItem(name=name, command=command)
        item.name = name
        item.command = command
        item.item_type = self.type_var.get()
        item.icon = self.icon_var.get().strip() or "↗"
        item.description = self.description_var.get().strip()
        item.is_pinned = self.pinned_var.get()

        self.selected_item = LauncherService.upsert_item(item)
        self.status_var.set(f"Saved shortcut: {item.name}")
        self.refresh_items()

    def delete_selected(self) -> None:
        if self.selected_item is None:
            self.status_var.set("Select a shortcut before deleting.")
            return

        name = self.selected_item.name
        LauncherService.delete_item(self.selected_item.item_id)
        self.new_item()
        self.status_var.set(f"Deleted shortcut: {name}")

    def launch_selected(self) -> None:
        if self.selected_item is None:
            self.status_var.set("Select or save a shortcut before launching.")
            return

        self.launch_item(self.selected_item.item_id)

    def launch_item(self, item_id: str) -> None:
        success, message = LauncherService.launch_item(item_id)
        self.status_var.set(message)
        if success:
            refreshed = next((item for item in LauncherService.load_items() if item.item_id == item_id), None)
            if refreshed is not None and self.selected_item and self.selected_item.item_id == item_id:
                self.selected_item = refreshed
            self.refresh_items()

    def browse_folder(self) -> None:
        folder = filedialog.askdirectory(initialdir=str(Path.home()))
        if folder:
            self.type_var.set("Folder")
            self.command_var.set(folder)
            if not self.name_var.get().strip():
                self.name_var.set(Path(folder).name or "Folder Shortcut")
