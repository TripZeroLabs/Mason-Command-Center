"""Mason Projects view."""

from __future__ import annotations

import customtkinter as ctk

from app.models.project import Project
from app.services.projects_service import ProjectsService
from app.views.base_view import BaseView


class ProjectsView(BaseView):
    """Project workspace for roadmap, status, links, and release planning."""

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title="Mason Projects",
            subtitle="Track active builds, releases, GitHub links, local folders, and project notes.",
        )

        self.projects_service = ProjectsService()
        self.selected_project_id: str | None = None
        self.project_buttons: dict[str, ctk.CTkButton] = {}

        self._build_projects_workspace()
        self._refresh_project_list()
        self._refresh_stats()

        first_project = self.projects_service.all_projects()[0] if self.projects_service.all_projects() else None
        if first_project:
            self._select_project(first_project.project_id)

    def _build_projects_workspace(self) -> None:
        """Create the project manager layout without changing the frozen global UI."""
        self.body.grid_columnconfigure(0, weight=1)

        workspace = ctk.CTkFrame(self.body, fg_color="transparent")
        workspace.grid(row=1, column=0, padx=44, pady=(0, 44), sticky="nsew")
        workspace.grid_columnconfigure(0, minsize=390)
        workspace.grid_columnconfigure(1, weight=1)
        workspace.grid_rowconfigure(0, weight=1)

        self._build_project_list_panel(workspace)
        self._build_project_editor_panel(workspace)

    def _build_project_list_panel(self, master) -> None:
        panel = ctk.CTkFrame(
            master,
            fg_color=self.colors["card_bg"],
            border_width=1,
            border_color=self.colors["border"],
            corner_radius=18,
        )
        panel.grid(row=0, column=0, padx=(0, 16), sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(4, weight=1)

        header = ctk.CTkFrame(panel, fg_color="transparent")
        header.grid(row=0, column=0, padx=18, pady=(18, 10), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="PROJECT LIBRARY",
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
            command=self._create_project,
        )
        new_button.grid(row=0, column=1, padx=(10, 0), sticky="e")

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_project_list())
        search = ctk.CTkEntry(
            panel,
            textvariable=self.search_var,
            placeholder_text="Search projects, links, paths, or notes...",
            height=42,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            placeholder_text_color=self.colors["text_faint"],
        )
        search.grid(row=1, column=0, padx=18, pady=(0, 12), sticky="ew")

        self.status_filter_var = ctk.StringVar(value="All")
        self.status_filter = ctk.CTkComboBox(
            panel,
            values=["All", *ProjectsService.STATUSES],
            variable=self.status_filter_var,
            height=38,
            corner_radius=10,
            fg_color=self.colors["input_bg"],
            button_color=self.colors["primary_dim"],
            button_hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            dropdown_fg_color=self.colors["panel_bg"],
            dropdown_hover_color=self.colors["primary_dim"],
            dropdown_text_color=self.colors["text_soft"],
            command=lambda _: self._refresh_project_list(),
        )
        self.status_filter.grid(row=2, column=0, padx=18, pady=(0, 14), sticky="ew")

        self.stats_label = ctk.CTkLabel(
            panel,
            text="",
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=12),
            anchor="w",
        )
        self.stats_label.grid(row=3, column=0, padx=20, pady=(0, 8), sticky="ew")

        self.projects_list = ctk.CTkScrollableFrame(
            panel,
            fg_color="transparent",
            scrollbar_button_color=self.colors["border_soft"],
            scrollbar_button_hover_color=self.colors["primary_dim"],
        )
        self.projects_list.grid(row=4, column=0, padx=10, pady=(0, 14), sticky="nsew")
        self.projects_list.grid_columnconfigure(0, weight=1)

    def _build_project_editor_panel(self, master) -> None:
        panel = ctk.CTkFrame(
            master,
            fg_color=self.colors["card_bg"],
            border_width=1,
            border_color=self.colors["border"],
            corner_radius=18,
        )
        panel.grid(row=0, column=1, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        toolbar = ctk.CTkFrame(panel, fg_color="transparent")
        toolbar.grid(row=0, column=0, padx=22, pady=(20, 12), sticky="ew")
        toolbar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            toolbar,
            text="PROJECT WORKSPACE",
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
            command=self._save_current_project,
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
            command=self._delete_current_project,
        )
        delete_button.grid(row=0, column=4, sticky="e")

        form = ctk.CTkScrollableFrame(
            panel,
            corner_radius=0,
            fg_color="transparent",
            scrollbar_button_color=self.colors["border_soft"],
            scrollbar_button_hover_color=self.colors["primary_dim"],
        )
        form.grid(row=1, column=0, padx=22, pady=(0, 22), sticky="nsew")
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, minsize=230)

        self.name_var = ctk.StringVar()
        self.version_var = ctk.StringVar()
        self.status_var = ctk.StringVar(value="Planning")
        self.repo_var = ctk.StringVar()
        self.path_var = ctk.StringVar()
        self.progress_var = ctk.IntVar(value=0)

        self.name_entry = self._entry(form, self.name_var, "Project name...", row=0, column=0)
        self.name_entry.bind("<Return>", lambda _: self._save_current_project())

        self.version_entry = self._entry(form, self.version_var, "Version, like 0.4.0", row=0, column=1)

        self.status_combo = ctk.CTkComboBox(
            form,
            values=ProjectsService.STATUSES,
            variable=self.status_var,
            height=44,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            button_color=self.colors["primary_dim"],
            button_hover_color=self.colors["primary_hover"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            dropdown_fg_color=self.colors["panel_bg"],
            dropdown_hover_color=self.colors["primary_dim"],
            dropdown_text_color=self.colors["text_soft"],
        )
        self.status_combo.grid(row=1, column=0, padx=(0, 12), pady=(0, 12), sticky="ew")

        progress_box = ctk.CTkFrame(form, fg_color=self.colors["panel_bg"], corner_radius=12)
        progress_box.grid(row=1, column=1, pady=(0, 12), sticky="ew")
        progress_box.grid_columnconfigure(0, weight=1)

        self.progress_label = ctk.CTkLabel(
            progress_box,
            text="Progress: 0%",
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        )
        self.progress_label.grid(row=0, column=0, padx=14, pady=(8, 0), sticky="ew")

        self.progress_slider = ctk.CTkSlider(
            progress_box,
            from_=0,
            to=100,
            number_of_steps=100,
            variable=self.progress_var,
            progress_color=self.colors["cyan"],
            button_color=self.colors["primary"],
            button_hover_color=self.colors["primary_hover"],
            command=self._update_progress_label,
        )
        self.progress_slider.grid(row=1, column=0, padx=14, pady=(2, 10), sticky="ew")

        self.repo_entry = self._entry(form, self.repo_var, "GitHub repository URL...", row=2, column=0, columnspan=2)
        self.path_entry = self._entry(form, self.path_var, "Local folder path...", row=3, column=0, columnspan=2)

        self.description_box = self._text_box(form, "Project description...", row=4, height=110)
        self.notes_box = self._text_box(form, "Roadmap notes, bugs, release goals, next steps...", row=5, height=260)

    def _entry(self, master, variable: ctk.StringVar, placeholder: str, row: int, column: int, columnspan: int = 1):
        entry = ctk.CTkEntry(
            master,
            textvariable=variable,
            placeholder_text=placeholder,
            height=44,
            corner_radius=12,
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            placeholder_text_color=self.colors["text_faint"],
        )
        padx = (0, 12) if column == 0 and columnspan == 1 else 0
        entry.grid(row=row, column=column, columnspan=columnspan, padx=padx, pady=(0, 12), sticky="ew")
        return entry

    def _text_box(self, master, placeholder: str, row: int, height: int):
        box = ctk.CTkTextbox(
            master,
            height=height,
            corner_radius=14,
            fg_color=self.colors["input_bg"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=14),
            wrap="word",
        )
        box.grid(row=row, column=0, columnspan=2, pady=(0, 12), sticky="ew")
        box.insert("1.0", placeholder)
        box.bind("<Control-s>", lambda _: self._save_current_project())
        return box

    def _refresh_project_list(self) -> None:
        """Refresh project buttons after searching, filtering, or saving."""
        for child in self.projects_list.winfo_children():
            child.destroy()
        self.project_buttons.clear()

        projects = self.projects_service.search(
            self.search_var.get() if hasattr(self, "search_var") else "",
            self.status_filter_var.get() if hasattr(self, "status_filter_var") else "All",
        )

        if not projects:
            ctk.CTkLabel(
                self.projects_list,
                text="No projects found.",
                text_color=self.colors["text_muted"],
                font=ctk.CTkFont(size=14),
            ).grid(row=0, column=0, padx=12, pady=18, sticky="ew")
            return

        for row, project in enumerate(projects):
            button = ctk.CTkButton(
                self.projects_list,
                text=self._format_project_button_text(project),
                anchor="w",
                height=94,
                corner_radius=14,
                fg_color=self._project_button_color(project),
                hover_color=self.colors["primary_dim"],
                border_width=1,
                border_color=self.colors["border_active"] if project.project_id == self.selected_project_id else self.colors["border_soft"],
                text_color=self.colors["text"],
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda project_id=project.project_id: self._select_project(project_id),
            )
            button.grid(row=row, column=0, padx=8, pady=6, sticky="ew")
            self.project_buttons[project.project_id] = button

    def _format_project_button_text(self, project: Project) -> str:
        pin = "★ " if project.pinned else ""
        updated = project.updated_at.strftime("%b %d, %I:%M %p")
        return f"{pin}{project.name}\n{project.status} • v{project.version} • {project.progress}%\nUpdated {updated}"

    def _project_button_color(self, project: Project) -> str:
        if project.project_id == self.selected_project_id:
            return self.colors["primary_dim"]
        return self.colors["panel_bg"]

    def _select_project(self, project_id: str) -> None:
        project = self.projects_service.get_project(project_id)
        if project is None:
            return

        self.selected_project_id = project.project_id
        self.name_var.set(project.name)
        self.version_var.set(project.version)
        self.status_var.set(project.status)
        self.repo_var.set(project.repository_url)
        self.path_var.set(project.local_path)
        self.progress_var.set(project.progress)
        self._update_progress_label(project.progress)
        self._set_text(self.description_box, project.description)
        self._set_text(self.notes_box, project.notes)
        self._update_status(project)
        self.pin_button.configure(text="Unpin" if project.pinned else "Pin")
        self._refresh_project_list()

    def _create_project(self) -> None:
        project = self.projects_service.create_project()
        self.search_var.set("")
        self.status_filter_var.set("All")
        self._refresh_project_list()
        self._refresh_stats()
        self._select_project(project.project_id)
        self.name_entry.focus_set()
        self.name_entry.select_range(0, "end")

    def _save_current_project(self) -> None:
        if self.selected_project_id is None:
            return

        project = self.projects_service.update_project(
            self.selected_project_id,
            self.name_var.get(),
            self.status_var.get(),
            self.version_var.get(),
            self.description_box.get("1.0", "end-1c"),
            self.repo_var.get(),
            self.path_var.get(),
            self.notes_box.get("1.0", "end-1c"),
            self.progress_var.get(),
        )
        if project:
            self._update_status(project, prefix="Saved")
            self._refresh_project_list()
            self._refresh_stats()

    def _delete_current_project(self) -> None:
        if self.selected_project_id is None:
            return

        self.projects_service.delete_project(self.selected_project_id)
        self.selected_project_id = None
        self.name_var.set("")
        self.version_var.set("")
        self.status_var.set("Planning")
        self.repo_var.set("")
        self.path_var.set("")
        self.progress_var.set(0)
        self._update_progress_label(0)
        self._set_text(self.description_box, "")
        self._set_text(self.notes_box, "")
        self.status_label.configure(text="Deleted project")
        self._refresh_project_list()
        self._refresh_stats()

        projects = self.projects_service.all_projects()
        if projects:
            self._select_project(projects[0].project_id)

    def _toggle_pin(self) -> None:
        if self.selected_project_id is None:
            return

        project = self.projects_service.toggle_pin(self.selected_project_id)
        if project:
            self.pin_button.configure(text="Unpin" if project.pinned else "Pin")
            self._update_status(project, prefix="Updated")
            self._refresh_project_list()

    def _refresh_stats(self) -> None:
        counts = self.projects_service.summary_counts()
        self.stats_label.configure(
            text=f"{counts['Total']} total  •  {counts.get('In Progress', 0)} active  •  {counts.get('Testing', 0)} testing  •  {counts.get('Completed', 0)} done"
        )

    def _update_progress_label(self, value: float | int) -> None:
        self.progress_label.configure(text=f"Progress: {int(float(value))}%")

    def _update_status(self, project: Project, prefix: str = "Modified") -> None:
        saved_time = project.updated_at.strftime("%I:%M %p")
        self.status_label.configure(text=f"{prefix} • {saved_time}")

    @staticmethod
    def _set_text(textbox: ctk.CTkTextbox, value: str) -> None:
        textbox.delete("1.0", "end")
        textbox.insert("1.0", value)
