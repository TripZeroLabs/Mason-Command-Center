"""Live system monitor view."""

from __future__ import annotations

import customtkinter as ctk

from app.services.system_service import SystemService, SystemSnapshot
from app.views.base_view import BaseView
from app.widgets.card import Card


class SystemView(BaseView):
    """Live system monitor page for resources and developer services."""

    REFRESH_MS = 2500

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title="System Monitor",
            subtitle="Live resource usage, developer tools, and service health.",
        )

        self.metric_labels: dict[str, ctk.CTkLabel] = {}
        self.metric_details: dict[str, ctk.CTkLabel] = {}
        self.metric_bars: dict[str, ctk.CTkProgressBar] = {}
        self.info_labels: dict[str, ctk.CTkLabel] = {}
        self.status_labels: dict[str, ctk.CTkLabel] = {}
        self._refresh_job: str | None = None

        self._build_system_dashboard()
        self._refresh()

    def _build_system_dashboard(self) -> None:
        """Build the system dashboard layout without changing the frozen UI style."""
        self.body.grid_columnconfigure(0, weight=1)

        dashboard = ctk.CTkFrame(self.body, fg_color="transparent")
        dashboard.grid(row=1, column=0, padx=36, pady=(0, 44), sticky="nsew")
        dashboard.grid_columnconfigure((0, 1, 2), weight=1, uniform="system")

        self._build_resource_card(dashboard).grid(
            row=0, column=0, columnspan=3, padx=0, pady=(0, 18), sticky="nsew"
        )
        self._build_environment_card(dashboard).grid(
            row=1, column=0, padx=(0, 12), pady=(0, 18), sticky="nsew"
        )
        self._build_services_card(dashboard).grid(
            row=1, column=1, padx=12, pady=(0, 18), sticky="nsew"
        )
        self._build_machine_card(dashboard).grid(
            row=1, column=2, padx=(12, 0), pady=(0, 18), sticky="nsew"
        )

    def _build_resource_card(self, master) -> Card:
        card = Card(master, "Live resources", icon="⌁", accent=self.colors["cyan"], min_height=360)
        grid = ctk.CTkFrame(card.content, fg_color="transparent")
        grid.grid(row=0, column=0, padx=24, pady=(12, 24), sticky="ew")
        grid.grid_columnconfigure((0, 1, 2), weight=1, uniform="metrics")

        self._build_metric_tile(grid, "CPU", "cpu", self.colors["primary"], 0)
        self._build_metric_tile(grid, "Memory", "ram", self.colors["cyan"], 1)
        self._build_metric_tile(grid, "Disk", "disk", self.colors["purple"], 2)
        return card

    def _build_metric_tile(self, master, title: str, key: str, color: str, column: int) -> None:
        tile = ctk.CTkFrame(
            master,
            fg_color=self.colors["panel_bg"],
            border_width=1,
            border_color=self.colors["border_soft"],
            corner_radius=16,
        )
        tile.grid(row=0, column=column, padx=10, sticky="nsew")
        tile.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            tile,
            text=title.upper(),
            text_color=self.colors["text_muted"],
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=22, pady=(20, 0), sticky="ew")

        value = ctk.CTkLabel(
            tile,
            text="0%",
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=42, weight="bold"),
        )
        value.grid(row=1, column=0, padx=22, pady=(10, 0), sticky="w")

        detail = ctk.CTkLabel(
            tile,
            text="Loading...",
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=14),
            anchor="w",
        )
        detail.grid(row=2, column=0, padx=22, pady=(4, 18), sticky="ew")

        progress = ctk.CTkProgressBar(
            tile,
            height=10,
            corner_radius=8,
            fg_color=self.colors["border_soft"],
            progress_color=color,
        )
        progress.grid(row=3, column=0, padx=22, pady=(0, 22), sticky="ew")
        progress.set(0)

        self.metric_labels[key] = value
        self.metric_details[key] = detail
        self.metric_bars[key] = progress

    def _build_environment_card(self, master) -> Card:
        card = Card(master, "Developer environment", icon=">_", accent=self.colors["primary"], min_height=360)
        rows = [
            ("Python", "python_version"),
            ("Environment", "environment"),
            ("Python Path", "python_path"),
            ("Git", "git_version"),
        ]
        self._build_info_rows(card.content, rows, self.info_labels)
        return card

    def _build_services_card(self, master) -> Card:
        card = Card(master, "Service health", icon="◉", accent=self.colors["green"], min_height=360)
        rows = [
            ("Internet", "internet_status"),
            ("Ollama", "ollama_status"),
            ("Docker", "docker_status"),
            ("Processes", "active_processes"),
        ]
        self._build_info_rows(card.content, rows, self.status_labels)
        return card

    def _build_machine_card(self, master) -> Card:
        card = Card(master, "Machine snapshot", icon="▣", accent=self.colors["purple"], min_height=360)
        rows = [
            ("Host", "hostname"),
            ("OS", "os_name"),
            ("Uptime", "uptime"),
            ("Battery", "battery"),
        ]
        self._build_info_rows(card.content, rows, self.info_labels)
        return card

    def _build_info_rows(self, master, rows: list[tuple[str, str]], target: dict[str, ctk.CTkLabel]) -> None:
        area = ctk.CTkFrame(master, fg_color="transparent")
        area.grid(row=0, column=0, padx=24, pady=(10, 20), sticky="ew")
        area.grid_columnconfigure(1, weight=1)

        for row, (label_text, key) in enumerate(rows):
            ctk.CTkLabel(
                area,
                text=label_text,
                text_color=self.colors["text_muted"],
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
            ).grid(row=row, column=0, padx=(0, 14), pady=10, sticky="w")

            value = ctk.CTkLabel(
                area,
                text="Loading...",
                text_color=self.colors["text"],
                font=ctk.CTkFont(size=13),
                anchor="e",
                wraplength=260,
            )
            value.grid(row=row, column=1, pady=10, sticky="e")
            target[key] = value

    def _refresh(self) -> None:
        """Refresh live system data and reschedule the next update."""
        try:
            snapshot = SystemService.get_snapshot()
            self._update_metrics(snapshot)
            self._update_info(snapshot)
        finally:
            if self.winfo_exists():
                self._refresh_job = self.after(self.REFRESH_MS, self._refresh)

    def _update_metrics(self, snapshot: SystemSnapshot) -> None:
        metric_data = {
            "cpu": (snapshot.cpu_percent, f"{snapshot.active_processes} active processes"),
            "ram": (snapshot.ram_percent, f"{snapshot.ram_used_gb} GB / {snapshot.ram_total_gb} GB used"),
            "disk": (snapshot.disk_percent, f"{snapshot.disk_used_gb} GB / {snapshot.disk_total_gb} GB used"),
        }

        for key, (value, detail) in metric_data.items():
            self.metric_labels[key].configure(text=f"{value}%")
            self.metric_details[key].configure(text=detail)
            self.metric_bars[key].set(value / 100)

    def _update_info(self, snapshot: SystemSnapshot) -> None:
        battery = "Desktop / unavailable"
        if snapshot.battery_percent is not None:
            plugged = "plugged in" if snapshot.battery_plugged else "on battery"
            battery = f"{snapshot.battery_percent}% ({plugged})"

        info_values = {
            "python_version": snapshot.python_version,
            "environment": SystemService.get_current_environment(),
            "python_path": SystemService.get_python_executable(),
            "git_version": snapshot.git_version,
            "hostname": snapshot.hostname,
            "os_name": snapshot.os_name,
            "uptime": snapshot.uptime,
            "battery": battery,
        }
        status_values = {
            "internet_status": snapshot.internet_status,
            "ollama_status": snapshot.ollama_status,
            "docker_status": snapshot.docker_status,
            "active_processes": str(snapshot.active_processes),
        }

        for key, value in info_values.items():
            if key in self.info_labels:
                self.info_labels[key].configure(text=value)

        for key, value in status_values.items():
            if key in self.status_labels:
                color = self._status_color(value)
                self.status_labels[key].configure(text=value, text_color=color)

    def _status_color(self, value: str) -> str:
        normalized = value.lower()
        if normalized in {"online", "running"}:
            return self.colors["green"]
        if normalized in {"installed", "unavailable"}:
            return self.colors["warning"]
        if normalized in {"offline", "not installed"}:
            return self.colors["error"]
        return self.colors["text"]
