"""Home dashboard view."""

from __future__ import annotations

import platform
from datetime import datetime

import customtkinter as ctk

from app.config import USER_DISPLAY_NAME
from app.services.system_service import SystemService
from app.views.base_view import BaseView
from app.widgets.card import Card


class HomeView(BaseView):
    """High-detail dashboard styled after the selected Hex Command mockup."""

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title=f"Welcome back, {USER_DISPLAY_NAME}",
            subtitle="Here's what's happening with your command center today.",
        )
        self._build_dashboard()

    def _build_dashboard(self) -> None:
        self.body.grid_columnconfigure(0, weight=1)

        date_label = ctk.CTkLabel(
            self.header,
            text=f"▦  {datetime.now().strftime('%B %d, %Y')}\n{datetime.now().strftime('%A, %I:%M %p')}",
            text_color=self.colors["cyan_soft"],
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        date_label.grid(row=0, column=1, rowspan=2, padx=(20, 0), sticky="e")

        dashboard = ctk.CTkFrame(self.body, fg_color="transparent")
        dashboard.grid(row=1, column=0, padx=36, pady=(0, 44), sticky="nsew")
        dashboard.grid_columnconfigure(0, weight=2, uniform="dash")
        dashboard.grid_columnconfigure(1, weight=2, uniform="dash")
        dashboard.grid_columnconfigure(2, weight=2, uniform="dash")

        self._focus_card(dashboard).grid(row=0, column=0, padx=(0, 12), pady=(0, 16), sticky="nsew")
        self._system_card(dashboard).grid(row=0, column=1, padx=12, pady=(0, 16), sticky="nsew")
        self._ai_chat_card(dashboard).grid(row=0, column=2, rowspan=2, padx=(12, 0), pady=(0, 16), sticky="nsew")
        self._projects_card(dashboard).grid(row=1, column=0, columnspan=2, padx=(0, 12), pady=(0, 16), sticky="nsew")
        self._quick_launch_card(dashboard).grid(row=2, column=0, columnspan=2, padx=(0, 12), pady=(0, 16), sticky="nsew")
        self._notes_card(dashboard).grid(row=2, column=2, padx=(12, 0), pady=(0, 16), sticky="nsew")

    def _focus_card(self, master) -> ctk.CTkFrame:
        frame = Card(master, "Today's focus", icon="◎", accent=self.colors["primary"], min_height=330)
        tasks = [
            ("☑", "Finish Mason Command Center UI"),
            ("☑", "Review GitHub repository"),
            ("☐", "Plan Homeschool OS features"),
            ("☐", "Update Mason Vault documentation"),
            ("☐", "Prepare content for YouTube"),
        ]
        box = ctk.CTkFrame(frame.content, fg_color="transparent")
        box.grid(row=0, column=0, padx=24, pady=(12, 18), sticky="ew")
        box.grid_columnconfigure(0, weight=1)
        for row, (mark, text) in enumerate(tasks):
            ctk.CTkLabel(
                box,
                text=f"{mark}   {text}",
                text_color=self.colors["text_soft"],
                font=ctk.CTkFont(size=15),
                anchor="w",
            ).grid(row=row, column=0, pady=(0, 18), sticky="ew")
        return frame

    def _system_card(self, master) -> ctk.CTkFrame:
        frame = Card(master, "System snapshot", icon="⌁", accent=self.colors["cyan"], min_height=330)
        stats = SystemService.get_snapshot()
        meters = ctk.CTkFrame(frame.content, fg_color="transparent")
        meters.grid(row=0, column=0, padx=20, pady=(10, 22), sticky="ew")
        meters.grid_columnconfigure((0, 1, 2), weight=1)
        for col, (label, value, color) in enumerate([
            ("CPU", stats.cpu_percent, self.colors["primary"]),
            ("RAM", stats.ram_percent, self.colors["cyan"]),
            ("Disk", stats.disk_percent, self.colors["purple"]),
        ]):
            meter = ctk.CTkFrame(meters, fg_color="transparent", width=100, height=100)
            meter.grid(row=0, column=col, padx=6, sticky="n")
            meter.grid_propagate(False)
            ring = ctk.CTkFrame(meter, fg_color="transparent", border_width=5, border_color=color, corner_radius=42, width=84, height=84)
            ring.place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(ring, text=f"{label}\n{value}%", text_color=self.colors["text"], font=ctk.CTkFont(size=16, weight="bold")).place(relx=0.5, rely=0.5, anchor="center")

        details = ctk.CTkFrame(frame.content, fg_color="transparent")
        details.grid(row=1, column=0, padx=24, pady=(0, 16), sticky="ew")
        details.grid_columnconfigure(1, weight=1)
        items = [
            ("OS", f"{platform.system()} ({platform.release()})"),
            ("Uptime", "2d 14h 32m"),
            ("Python", platform.python_version()),
            ("Environment", ".venv"),
        ]
        for row, (left, right) in enumerate(items):
            ctk.CTkLabel(details, text=left, text_color=self.colors["text_soft"], anchor="w", font=ctk.CTkFont(size=13)).grid(row=row, column=0, pady=5, sticky="w")
            ctk.CTkLabel(details, text=right, text_color=self.colors["text"], anchor="e", font=ctk.CTkFont(size=13)).grid(row=row, column=1, pady=5, sticky="e")
        return frame

    def _projects_card(self, master) -> ctk.CTkFrame:
        frame = Card(master, "Active projects", icon="▱", accent=self.colors["primary"], min_height=240)
        projects = [
            ("Mason Command Center", 65, self.colors["primary"]),
            ("Mason Vault", 80, self.colors["cyan"]),
            ("Homeschool OS", 40, self.colors["purple"]),
            ("TripZero Labs Website", 75, self.colors["green"]),
        ]
        area = ctk.CTkFrame(frame.content, fg_color="transparent")
        area.grid(row=0, column=0, padx=24, pady=(6, 18), sticky="ew")
        area.grid_columnconfigure(0, weight=1)
        for row, (name, progress, color) in enumerate(projects):
            line = ctk.CTkFrame(area, fg_color="transparent")
            line.grid(row=row, column=0, pady=(0, 12), sticky="ew")
            line.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(line, text=f"•  {name}", text_color=self.colors["text_soft"], anchor="w", font=ctk.CTkFont(size=14)).grid(row=0, column=0, sticky="ew")
            ctk.CTkLabel(line, text=f"{progress}%", text_color=self.colors["text"], font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=1, sticky="e")
            bar = ctk.CTkProgressBar(line, height=6, corner_radius=8, progress_color=color, fg_color=self.colors["border_soft"])
            bar.grid(row=1, column=0, columnspan=2, pady=(7, 0), sticky="ew")
            bar.set(progress / 100)
        return frame

    def _quick_launch_card(self, master) -> ctk.CTkFrame:
        frame = Card(master, "Quick launch", icon="↗", accent=self.colors["primary"], min_height=220)
        launchers = [("VS Code", "◆"), ("Terminal", ">_"), ("GitHub", "◉"), ("Brave", "⬢"), ("Files", "▰")]
        row_frame = ctk.CTkFrame(frame.content, fg_color="transparent")
        row_frame.grid(row=0, column=0, padx=22, pady=(8, 20), sticky="ew")
        row_frame.grid_columnconfigure(tuple(range(len(launchers))), weight=1)
        for col, (name, icon) in enumerate(launchers):
            tile = ctk.CTkButton(
                row_frame,
                text=f"{icon}\n{name}",
                height=112,
                corner_radius=14,
                fg_color=self.colors["panel_bg"],
                hover_color=self.colors["primary_dim"],
                border_width=1,
                border_color=self.colors["border_soft"],
                text_color=self.colors["text"],
                font=ctk.CTkFont(size=15, weight="bold"),
            )
            tile.grid(row=0, column=col, padx=10, sticky="ew")
        return frame

    def _notes_card(self, master) -> ctk.CTkFrame:
        frame = Card(master, "Recent notes", icon="▤", accent=self.colors["cyan"], min_height=370)
        notes = [
            ("Mason Command Center Ideas", "Today"),
            ("Homeschool OS Feature List", "Yesterday"),
            ("TripZero Labs Roadmap", "Yesterday"),
            ("Python Learning Notes", "May 31"),
            ("YouTube Video Ideas", "May 30"),
        ]
        area = ctk.CTkFrame(frame.content, fg_color="transparent")
        area.grid(row=0, column=0, padx=22, pady=(8, 16), sticky="ew")
        area.grid_columnconfigure(0, weight=1)
        for row, (title, date) in enumerate(notes):
            line = ctk.CTkFrame(area, fg_color="transparent")
            line.grid(row=row, column=0, pady=(0, 14), sticky="ew")
            line.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(line, text=title, text_color=self.colors["text_soft"], anchor="w", font=ctk.CTkFont(size=14)).grid(row=0, column=0, sticky="ew")
            ctk.CTkLabel(line, text=date, text_color=self.colors["text_muted"], font=ctk.CTkFont(size=13)).grid(row=0, column=1, sticky="e")
        return frame

    def _ai_chat_card(self, master) -> ctk.CTkFrame:
        frame = Card(master, "AI Chat", icon="▣", accent=self.colors["cyan"], min_height=596)
        chat = ctk.CTkFrame(frame.content, fg_color="transparent")
        chat.grid(row=0, column=0, padx=20, pady=(6, 14), sticky="ew")
        chat.grid_columnconfigure(0, weight=1)
        bubbles = [
            ("Mason", "Hey Dylan! 👋\nI'm Mason AI, your assistant.\nHow can I help you today?"),
            ("You", "Give me ideas for features\nin Mason Command Center."),
            ("Mason", "Here are a few ideas:\n• Advanced task planner\n• Custom templates\n• Cloud sync for notes\n• Focus timer & habits\n• Data backups"),
        ]
        for row, (speaker, text) in enumerate(bubbles):
            is_user = speaker == "You"
            bubble = ctk.CTkFrame(
                chat,
                fg_color=self.colors["primary"] if is_user else self.colors["panel_alt"],
                border_width=1,
                border_color=self.colors["border"] if not is_user else self.colors["primary_hover"],
                corner_radius=12,
            )
            bubble.grid(row=row, column=0, padx=(72 if is_user else 0, 0 if is_user else 54), pady=(0, 16), sticky="e" if is_user else "w")
            ctk.CTkLabel(bubble, text=text, text_color=self.colors["text"], font=ctk.CTkFont(size=13), anchor="w").grid(row=0, column=0, padx=16, pady=12, sticky="w")
        input_row = ctk.CTkFrame(frame.content, fg_color=self.colors["panel_bg"], border_width=1, border_color=self.colors["border_soft"], corner_radius=14)
        input_row.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="ew")
        input_row.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(input_row, text="Type your message...", text_color=self.colors["text_muted"], anchor="w", font=ctk.CTkFont(size=13)).grid(row=0, column=0, padx=14, pady=12, sticky="ew")
        ctk.CTkLabel(input_row, text="▷", text_color=self.colors["glow_cyan"], font=ctk.CTkFont(size=22, weight="bold")).grid(row=0, column=1, padx=(0, 14))
        return frame
