"""Mason Notes view."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.models.note import Note
from app.services.notes_service import NotesService
from app.views.base_view import BaseView


class NotesView(BaseView):
    """Local notes workspace for project plans and daily ideas."""

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title="Mason Notes",
            subtitle="Capture ideas, project plans, roadmaps, and development notes.",
        )

        self.notes_service = NotesService()
        self.selected_note_id: str | None = None
        self.note_buttons: dict[str, ctk.CTkButton] = {}

        self._build_notes_workspace()
        self._refresh_note_list()

        first_note = self.notes_service.all_notes()[0] if self.notes_service.all_notes() else None
        if first_note:
            self._select_note(first_note.note_id)

    def _build_notes_workspace(self) -> None:
        """Create the notes layout without changing the frozen global UI."""
        self.body.grid_columnconfigure(0, weight=1)

        workspace = ctk.CTkFrame(self.body, fg_color="transparent")
        workspace.grid(row=1, column=0, padx=44, pady=(0, 44), sticky="nsew")
        workspace.grid_columnconfigure(0, minsize=360)
        workspace.grid_columnconfigure(1, weight=1)
        workspace.grid_rowconfigure(0, weight=1)

        self._build_note_list_panel(workspace)
        self._build_editor_panel(workspace)

    def _build_note_list_panel(self, master) -> None:
        panel = ctk.CTkFrame(
            master,
            fg_color=self.colors["card_bg"],
            border_width=1,
            border_color=self.colors["border"],
            corner_radius=18,
        )
        panel.grid(row=0, column=0, padx=(0, 16), sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(panel, fg_color="transparent")
        header.grid(row=0, column=0, padx=18, pady=(18, 10), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="NOTES LIBRARY",
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")

        new_button = ctk.CTkButton(
            header,
            text="+ New",
            width=86,
            height=34,
            corner_radius=10,
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._create_note,
        )
        new_button.grid(row=0, column=1, padx=(10, 0), sticky="e")

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_note_list())
        search = ctk.CTkEntry(
            panel,
            textvariable=self.search_var,
            placeholder_text="Search title, body, or tags...",
            height=42,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            placeholder_text_color=self.colors["text_faint"],
        )
        search.grid(row=1, column=0, padx=18, pady=(0, 14), sticky="ew")

        self.notes_list = ctk.CTkScrollableFrame(
            panel,
            fg_color="transparent",
            scrollbar_button_color=self.colors["border_soft"],
            scrollbar_button_hover_color=self.colors["primary_dim"],
        )
        self.notes_list.grid(row=2, column=0, padx=10, pady=(0, 14), sticky="nsew")
        self.notes_list.grid_columnconfigure(0, weight=1)

    def _build_editor_panel(self, master) -> None:
        panel = ctk.CTkFrame(
            master,
            fg_color=self.colors["card_bg"],
            border_width=1,
            border_color=self.colors["border"],
            corner_radius=18,
        )
        panel.grid(row=0, column=1, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(3, weight=1)

        toolbar = ctk.CTkFrame(panel, fg_color="transparent")
        toolbar.grid(row=0, column=0, padx=22, pady=(20, 12), sticky="ew")
        toolbar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            toolbar,
            text="NOTE EDITOR",
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")

        self.status_label = ctk.CTkLabel(
            toolbar,
            text="Ready",
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=13),
        )
        self.status_label.grid(row=0, column=1, padx=(12, 12), sticky="e")

        self.pin_button = ctk.CTkButton(
            toolbar,
            text="Pin",
            width=72,
            height=34,
            corner_radius=10,
            fg_color=self.colors["panel_bg"],
            hover_color=self.colors["primary_dim"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            command=self._toggle_pin,
        )
        self.pin_button.grid(row=0, column=2, padx=(0, 10), sticky="e")

        save_button = ctk.CTkButton(
            toolbar,
            text="Save",
            width=80,
            height=34,
            corner_radius=10,
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._save_current_note,
        )
        save_button.grid(row=0, column=3, padx=(0, 10), sticky="e")

        delete_button = ctk.CTkButton(
            toolbar,
            text="Delete",
            width=86,
            height=34,
            corner_radius=10,
            fg_color=self.colors["panel_bg"],
            hover_color="#5B1720",
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            command=self._delete_current_note,
        )
        delete_button.grid(row=0, column=4, sticky="e")

        self.title_var = ctk.StringVar()
        self.title_entry = ctk.CTkEntry(
            panel,
            textvariable=self.title_var,
            placeholder_text="Note title...",
            height=48,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        self.title_entry.grid(row=1, column=0, padx=22, pady=(0, 12), sticky="ew")
        self.title_entry.bind("<Return>", lambda _: self._save_current_note())

        self.tags_var = ctk.StringVar()
        self.tags_entry = ctk.CTkEntry(
            panel,
            textvariable=self.tags_var,
            placeholder_text="Tags separated by commas, like: python, project, roadmap",
            height=40,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
        )
        self.tags_entry.grid(row=2, column=0, padx=22, pady=(0, 12), sticky="ew")

        self.editor = ctk.CTkTextbox(
            panel,
            corner_radius=14,
            fg_color=self.colors["input_bg"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=15),
            wrap="word",
        )
        self.editor.grid(row=3, column=0, padx=22, pady=(0, 22), sticky="nsew")
        self.editor.bind("<Control-s>", lambda _: self._save_current_note())

    def _refresh_note_list(self) -> None:
        """Refresh note buttons after searching or saving."""
        for child in self.notes_list.winfo_children():
            child.destroy()
        self.note_buttons.clear()

        notes = self.notes_service.search(self.search_var.get()) if hasattr(self, "search_var") else self.notes_service.all_notes()

        if not notes:
            ctk.CTkLabel(
                self.notes_list,
                text="No notes found.",
                text_color=self.colors["text_muted"],
                font=ctk.CTkFont(size=14),
            ).grid(row=0, column=0, padx=12, pady=18, sticky="ew")
            return

        for row, note in enumerate(notes):
            text = self._format_note_button_text(note)
            button = ctk.CTkButton(
                self.notes_list,
                text=text,
                anchor="w",
                height=74,
                corner_radius=14,
                fg_color=self._note_button_color(note),
                hover_color=self.colors["primary_dim"],
                border_width=1,
                border_color=self.colors["border_active"] if note.note_id == self.selected_note_id else self.colors["border_soft"],
                text_color=self.colors["text"],
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda note_id=note.note_id: self._select_note(note_id),
            )
            button.grid(row=row, column=0, padx=8, pady=6, sticky="ew")
            self.note_buttons[note.note_id] = button

    def _format_note_button_text(self, note: Note) -> str:
        pin = "★ " if note.pinned else ""
        tags = f"\n#{' #'.join(note.tags[:3])}" if note.tags else ""
        date = note.updated_at.strftime("%b %d, %I:%M %p")
        return f"{pin}{note.title}\n{date}{tags}"

    def _note_button_color(self, note: Note) -> str:
        if note.note_id == self.selected_note_id:
            return self.colors["primary_dim"]
        return self.colors["panel_bg"]

    def _select_note(self, note_id: str) -> None:
        note = self.notes_service.get_note(note_id)
        if note is None:
            return

        self.selected_note_id = note.note_id
        self.title_var.set(note.title)
        self.tags_var.set(", ".join(note.tags))
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", note.content)
        self._update_status(note)
        self._refresh_note_list()
        self.pin_button.configure(text="Unpin" if note.pinned else "Pin")

    def _create_note(self) -> None:
        note = self.notes_service.create_note(
            title="Untitled Note",
            content="# Untitled Note\n\nStart writing here...",
        )
        self.search_var.set("")
        self._refresh_note_list()
        self._select_note(note.note_id)
        self.title_entry.focus_set()
        self.title_entry.select_range(0, "end")

    def _save_current_note(self) -> None:
        if self.selected_note_id is None:
            return

        tags = [tag.strip() for tag in self.tags_var.get().split(",") if tag.strip()]
        note = self.notes_service.update_note(
            self.selected_note_id,
            self.title_var.get(),
            self.editor.get("1.0", "end-1c"),
            tags,
        )
        if note:
            self._update_status(note, prefix="Saved")
            self._refresh_note_list()

    def _delete_current_note(self) -> None:
        if self.selected_note_id is None:
            return

        self.notes_service.delete_note(self.selected_note_id)
        self.selected_note_id = None
        self.title_var.set("")
        self.tags_var.set("")
        self.editor.delete("1.0", "end")
        self.status_label.configure(text="Deleted note")
        self._refresh_note_list()

        notes = self.notes_service.all_notes()
        if notes:
            self._select_note(notes[0].note_id)

    def _toggle_pin(self) -> None:
        if self.selected_note_id is None:
            return

        note = self.notes_service.toggle_pin(self.selected_note_id)
        if note:
            self.pin_button.configure(text="Unpin" if note.pinned else "Pin")
            self._update_status(note, prefix="Updated")
            self._refresh_note_list()

    def _update_status(self, note: Note, prefix: str = "Modified") -> None:
        saved_time = note.updated_at.strftime("%I:%M %p")
        self.status_label.configure(text=f"{prefix} • {saved_time}")
