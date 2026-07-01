"""Startup splash screen for Mason Command Center."""

from __future__ import annotations

import time
import customtkinter as ctk

from app.config import APP_NAME, APP_TAGLINE, APP_VERSION
from app.services.theme_service import ThemeService
from app.widgets.hex_logo import MasonBrandBanner


class SplashScreen(ctk.CTk):
    """Polished startup window shown while core services initialize."""

    def __init__(self) -> None:
        super().__init__()

        self.colors = ThemeService.colors()
        self._messages: list[ctk.CTkLabel] = []

        self.title(f"{APP_NAME} Startup")
        self.geometry("620x470")
        self.resizable(False, False)
        self.configure(fg_color=self.colors["app_bg"])
        self.overrideredirect(True)

        self._center_window()
        self._build_ui()
        self.update_idletasks()
        self.update()

    def _center_window(self) -> None:
        """Center the splash screen on the active display."""
        width = 620
        height = 470
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width - width) / 2)
        y = int((screen_height - height) / 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_ui(self) -> None:
        """Create the Mason startup layout."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        shell = ctk.CTkFrame(
            self,
            fg_color=self.colors["panel_bg"],
            border_color=self.colors["primary_dim"],
            border_width=2,
            corner_radius=26,
        )
        shell.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        shell.grid_columnconfigure(0, weight=1)

        glow = ctk.CTkFrame(
            shell,
            height=4,
            fg_color=self.colors["glow_cyan"],
            corner_radius=999,
        )
        glow.grid(row=0, column=0, sticky="ew", padx=52, pady=(28, 10))

        brand = MasonBrandBanner(shell, width=360, height=128)
        brand.grid(row=1, column=0, pady=(6, 2))

        ctk.CTkLabel(
            shell,
            text=APP_TAGLINE.upper(),
            text_color=self.colors["text_muted"],
            font=("DejaVu Sans", 12, "bold"),
        ).grid(row=2, column=0, pady=(0, 18))

        self.status_label = ctk.CTkLabel(
            shell,
            text="Initializing workspace...",
            text_color=self.colors["text"],
            font=("DejaVu Sans", 20, "bold"),
        )
        self.status_label.grid(row=3, column=0, pady=(0, 12))

        sequence_frame = ctk.CTkFrame(shell, fg_color="transparent")
        sequence_frame.grid(row=4, column=0, sticky="ew", padx=74, pady=(0, 16))
        sequence_frame.grid_columnconfigure(0, weight=1)

        for step in self.startup_steps():
            label = ctk.CTkLabel(
                sequence_frame,
                text=f"○ {step}",
                anchor="w",
                text_color=self.colors["text_faint"],
                font=("DejaVu Sans", 13),
            )
            label.grid(row=len(self._messages), column=0, sticky="ew", pady=2)
            self._messages.append(label)

        self.progress = ctk.CTkProgressBar(
            shell,
            height=14,
            corner_radius=999,
            progress_color=self.colors["glow_cyan"],
            fg_color=self.colors["dark_glass"],
        )
        self.progress.grid(row=5, column=0, sticky="ew", padx=74, pady=(2, 14))
        self.progress.set(0)

        self.percent_label = ctk.CTkLabel(
            shell,
            text="0%",
            text_color=self.colors["cyan_soft"],
            font=("DejaVu Sans Mono", 13, "bold"),
        )
        self.percent_label.grid(row=6, column=0, pady=(0, 10))

        ctk.CTkLabel(
            shell,
            text=f"TripZero Labs  •  Version {APP_VERSION}",
            text_color=self.colors["text_faint"],
            font=("DejaVu Sans", 11),
        ).grid(row=7, column=0, pady=(0, 22))

    @staticmethod
    def startup_steps() -> list[str]:
        """Return visible startup sequence steps."""
        return [
            "Loading Mason Hex theme",
            "Preparing workspace folders",
            "Loading notes service",
            "Loading projects service",
            "Loading launcher shortcuts",
            "Checking local AI service",
            "Finalizing command center",
        ]

    def run_startup_sequence(self) -> None:
        """Animate startup progress before the main application opens."""
        steps = self.startup_steps()
        total = len(steps)

        for index, step in enumerate(steps, start=1):
            self.status_label.configure(text=step + "...")
            self._messages[index - 1].configure(
                text=f"✓ {step}",
                text_color=self.colors["cyan_soft"],
                font=("DejaVu Sans", 13, "bold"),
            )
            self._set_progress(index / total)
            self.update_idletasks()
            self.update()
            time.sleep(0.18)

        self.status_label.configure(text="Workspace ready")
        self._set_progress(1.0)
        self.update_idletasks()
        self.update()
        time.sleep(0.35)

    def _set_progress(self, value: float) -> None:
        """Update progress bar and percent label."""
        value = max(0.0, min(value, 1.0))
        self.progress.set(value)
        self.percent_label.configure(text=f"{int(value * 100)}%")
