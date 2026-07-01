"""Settings view for Mason Command Center."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from app.config import APP_VERSION, DATA_DIR
from app.models.settings import AppSettings
from app.services.settings_service import SettingsService
from app.views.base_view import BaseView
from app.widgets.card import Card


class SettingsView(BaseView):
    """Persistent settings workspace."""

    STARTUP_VIEWS = ["Home", "Notes", "Projects", "Planner", "Launcher", "System", "AI Chat", "Settings"]
    AI_MODELS = ["llama3.2", "llama3.1", "mistral", "codellama", "phi3", "gemma2"]
    AUTOSAVE_VALUES = ["15", "30", "60", "120", "300"]

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title="Settings",
            subtitle="Manage startup behavior, AI defaults, backups, and local workspace preferences.",
        )

        self.settings = SettingsService.load_settings()
        self.status_var = ctk.StringVar(value="Settings loaded.")

        self.name_var = ctk.StringVar(value=self.settings.user_display_name)
        self.startup_var = ctk.StringVar(value=self.settings.startup_view)
        self.model_var = ctk.StringVar(value=self.settings.default_ai_model)
        self.autosave_var = ctk.StringVar(value=str(self.settings.autosave_interval_seconds))
        self.backup_folder_var = ctk.StringVar(value=self.settings.backup_folder)
        self.notes_context_var = ctk.BooleanVar(value=self.settings.include_notes_context)
        self.projects_context_var = ctk.BooleanVar(value=self.settings.include_projects_context)
        self.backup_enabled_var = ctk.BooleanVar(value=self.settings.backup_enabled)
        self.confirm_delete_var = ctk.BooleanVar(value=self.settings.confirm_delete)
        self.splash_var = ctk.BooleanVar(value=self.settings.show_splash_screen)

        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_columnconfigure(1, weight=1)

        self._build_settings_grid()
        self._build_status_bar()

    def _build_settings_grid(self) -> None:
        workspace = ctk.CTkFrame(self.body, fg_color="transparent")
        workspace.grid(row=1, column=0, padx=44, pady=(0, 44), sticky="nsew")
        workspace.grid_columnconfigure(0, weight=1)
        workspace.grid_columnconfigure(1, weight=1)

        self._build_profile_card(workspace)
        self._build_ai_card(workspace)
        self._build_workspace_card(workspace)
        self._build_backup_card(workspace)
        self._build_actions_card(workspace)

    def _build_profile_card(self, master) -> None:
        card = Card(master, "Profile & Startup", icon="◈", accent=self.colors["cyan"], min_height=330)
        card.grid(row=0, column=0, padx=(0, 14), pady=(0, 18), sticky="nsew")
        card.content.grid_columnconfigure(0, weight=1)

        self._label(card.content, "Display name", 0)
        self._entry(card.content, self.name_var, 1, "Dylan")

        self._label(card.content, "Startup page", 2)
        ctk.CTkComboBox(
            card.content,
            values=self.STARTUP_VIEWS,
            variable=self.startup_var,
            height=42,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            button_color=self.colors["primary_dim"],
            button_hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            dropdown_fg_color=self.colors["panel_bg"],
            dropdown_text_color=self.colors["text"],
        ).grid(row=3, column=0, padx=22, pady=(0, 14), sticky="ew")

        self._switch(card.content, "Show splash screen on startup", self.splash_var, 4)
        self._switch(card.content, "Confirm before delete actions", self.confirm_delete_var, 5)

    def _build_ai_card(self, master) -> None:
        card = Card(master, "AI Defaults", icon="AI", accent=self.colors["primary"], min_height=330)
        card.grid(row=0, column=1, padx=(14, 0), pady=(0, 18), sticky="nsew")
        card.content.grid_columnconfigure(0, weight=1)

        self._label(card.content, "Default Ollama model", 0)
        ctk.CTkComboBox(
            card.content,
            values=self.AI_MODELS,
            variable=self.model_var,
            height=42,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            button_color=self.colors["primary_dim"],
            button_hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            dropdown_fg_color=self.colors["panel_bg"],
            dropdown_text_color=self.colors["text"],
        ).grid(row=1, column=0, padx=22, pady=(0, 14), sticky="ew")

        self._switch(card.content, "Include notes context by default", self.notes_context_var, 2)
        self._switch(card.content, "Include projects context by default", self.projects_context_var, 3)

        hint = ctk.CTkLabel(
            card.content,
            text="These defaults are saved now and can be wired deeper into the AI workflow as the app grows.",
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=13),
            wraplength=430,
            anchor="w",
            justify="left",
        )
        hint.grid(row=4, column=0, padx=22, pady=(10, 18), sticky="ew")

    def _build_workspace_card(self, master) -> None:
        card = Card(master, "Workspace", icon="▣", accent=self.colors["purple"], min_height=350)
        card.grid(row=1, column=0, padx=(0, 14), pady=(0, 18), sticky="nsew")
        card.content.grid_columnconfigure(0, weight=1)

        self._label(card.content, "Autosave interval", 0)
        ctk.CTkComboBox(
            card.content,
            values=self.AUTOSAVE_VALUES,
            variable=self.autosave_var,
            height=42,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            button_color=self.colors["primary_dim"],
            button_hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            dropdown_fg_color=self.colors["panel_bg"],
            dropdown_text_color=self.colors["text"],
        ).grid(row=1, column=0, padx=22, pady=(0, 14), sticky="ew")

        self._info_line(card.content, "App version", APP_VERSION, 2)
        self._info_line(card.content, "Data folder", str(Path(DATA_DIR)), 3)
        self._info_line(card.content, "Settings file", str(SettingsService.STORAGE_FILE), 4)

    def _build_backup_card(self, master) -> None:
        card = Card(master, "Backups", icon="↥", accent=self.colors["green"], min_height=350)
        card.grid(row=1, column=1, padx=(14, 0), pady=(0, 18), sticky="nsew")
        card.content.grid_columnconfigure(0, weight=1)

        self._switch(card.content, "Enable backup reminders", self.backup_enabled_var, 0)
        self._label(card.content, "Backup folder", 1)
        self._entry(card.content, self.backup_folder_var, 2, "data/backups")

        row = ctk.CTkFrame(card.content, fg_color="transparent")
        row.grid(row=3, column=0, padx=22, pady=(0, 14), sticky="ew")
        row.grid_columnconfigure(0, weight=1)

        self._button(row, "Choose Folder", self.choose_backup_folder, 0, self.colors["primary_dim"])
        self._button(row, "Create Backup", self.create_backup, 1, self.colors["green"])

        self._info_line(card.content, "Backup includes", "notes, projects, launcher, settings, and chat data", 4)

    def _build_actions_card(self, master) -> None:
        card = Card(master, "Settings Actions", icon=">_", accent=self.colors["warning"], min_height=220)
        card.grid(row=2, column=0, columnspan=2, padx=0, pady=(0, 18), sticky="ew")
        card.content.grid_columnconfigure((0, 1, 2), weight=1)

        self._button(card.content, "Save Settings", self.save_settings, 0, self.colors["primary"])
        self._button(card.content, "Reload Settings", self.reload_settings, 1, self.colors["primary_dim"])
        self._button(card.content, "Reset Defaults", self.reset_settings, 2, self.colors["error"])

    def _build_status_bar(self) -> None:
        bar = ctk.CTkFrame(
            self.body,
            fg_color=self.colors["panel_bg"],
            border_width=1,
            border_color=self.colors["border_soft"],
            corner_radius=16,
        )
        bar.grid(row=2, column=0, padx=44, pady=(0, 44), sticky="ew")
        bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            bar,
            textvariable=self.status_var,
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=14, sticky="ew")

    def _label(self, master, text: str, row: int) -> None:
        ctk.CTkLabel(
            master,
            text=text.upper(),
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).grid(row=row, column=0, padx=22, pady=(10, 6), sticky="ew")

    def _entry(self, master, variable: ctk.StringVar, row: int, placeholder: str) -> None:
        ctk.CTkEntry(
            master,
            textvariable=variable,
            placeholder_text=placeholder,
            height=42,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
        ).grid(row=row, column=0, padx=22, pady=(0, 14), sticky="ew")

    def _switch(self, master, text: str, variable: ctk.BooleanVar, row: int) -> None:
        ctk.CTkSwitch(
            master,
            text=text,
            variable=variable,
            progress_color=self.colors["primary"],
            button_color=self.colors["cyan"],
            button_hover_color=self.colors["cyan_soft"],
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=14),
        ).grid(row=row, column=0, padx=22, pady=(8, 10), sticky="w")

    def _button(self, master, text: str, command, column: int, color: str) -> None:
        ctk.CTkButton(
            master,
            text=text,
            height=42,
            corner_radius=12,
            command=command,
            fg_color=color,
            hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=column, padx=8, pady=14, sticky="ew")

    def _info_line(self, master, label: str, value: str, row: int) -> None:
        frame = ctk.CTkFrame(master, fg_color="transparent")
        frame.grid(row=row, column=0, padx=22, pady=7, sticky="ew")
        frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            frame,
            text=f"{label}:",
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
            width=120,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            frame,
            text=value,
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=13),
            anchor="w",
            wraplength=460,
        ).grid(row=0, column=1, sticky="ew")

    def _collect_settings(self) -> AppSettings:
        try:
            autosave_seconds = int(self.autosave_var.get())
        except ValueError:
            autosave_seconds = 30

        return AppSettings(
            settings_id=self.settings.settings_id,
            user_display_name=self.name_var.get().strip() or "Dylan",
            startup_view=self.startup_var.get() if self.startup_var.get() in self.STARTUP_VIEWS else "Home",
            default_ai_model=self.model_var.get().strip() or "llama3.2",
            include_notes_context=self.notes_context_var.get(),
            include_projects_context=self.projects_context_var.get(),
            autosave_interval_seconds=autosave_seconds,
            backup_enabled=self.backup_enabled_var.get(),
            backup_folder=self.backup_folder_var.get().strip() or "data/backups",
            confirm_delete=self.confirm_delete_var.get(),
            show_splash_screen=self.splash_var.get(),
            updated_at=self.settings.updated_at,
        )

    def save_settings(self) -> None:
        self.settings = SettingsService.save_settings(self._collect_settings())
        self.status_var.set("Settings saved.")

    def reload_settings(self) -> None:
        self.settings = SettingsService.load_settings()
        self.name_var.set(self.settings.user_display_name)
        self.startup_var.set(self.settings.startup_view)
        self.model_var.set(self.settings.default_ai_model)
        self.autosave_var.set(str(self.settings.autosave_interval_seconds))
        self.backup_folder_var.set(self.settings.backup_folder)
        self.notes_context_var.set(self.settings.include_notes_context)
        self.projects_context_var.set(self.settings.include_projects_context)
        self.backup_enabled_var.set(self.settings.backup_enabled)
        self.confirm_delete_var.set(self.settings.confirm_delete)
        self.splash_var.set(self.settings.show_splash_screen)
        self.status_var.set("Settings reloaded from disk.")

    def reset_settings(self) -> None:
        self.settings = SettingsService.reset_settings()
        self.reload_settings()
        self.status_var.set("Default settings restored.")

    def choose_backup_folder(self) -> None:
        selected = filedialog.askdirectory(title="Choose backup folder")
        if selected:
            self.backup_folder_var.set(selected)
            self.status_var.set("Backup folder selected. Save settings to keep this value.")

    def create_backup(self) -> None:
        self.save_settings()
        success, message = SettingsService.export_data_backup(self.backup_folder_var.get())
        self.status_var.set(message if success else f"Error: {message}")
