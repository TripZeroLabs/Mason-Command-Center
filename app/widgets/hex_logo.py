"""Vector Mason Hex Command branding widgets."""

from __future__ import annotations

import math
import tkinter as tk

from app.services.theme_service import ThemeService


class HexLogo(tk.Canvas):
    """Crisp, scalable Mason hex logo drawn as vector canvas shapes."""

    def __init__(self, master, size: int = 132, bg: str | None = None) -> None:
        self.colors = ThemeService.colors()
        super().__init__(
            master,
            width=size,
            height=size,
            bg=bg or self.colors["sidebar_bg"],
            highlightthickness=0,
            bd=0,
        )
        self.size = size
        self._draw_logo()

    def _hex_points(self, cx: float, cy: float, radius: float) -> list[float]:
        points: list[float] = []
        for index in range(6):
            angle = math.radians(60 * index - 30)
            points.extend((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        return points

    def _draw_logo(self) -> None:
        s = self.size
        c = s / 2
        bg = self.colors["panel_bg"]

        # Hex glow / double frame.
        for radius, color, width in [
            (s * 0.44, self.colors["primary_dim"], 10),
            (s * 0.415, self.colors["cyan_dim"], 6),
        ]:
            self.create_polygon(
                self._hex_points(c, c, radius),
                fill="",
                outline=color,
                width=width,
                joinstyle=tk.ROUND,
            )

        self.create_polygon(
            self._hex_points(c, c, s * 0.39),
            fill=bg,
            outline=self.colors["glow_cyan"],
            width=max(3, int(s * 0.032)),
            joinstyle=tk.ROUND,
        )
        self.create_polygon(
            self._hex_points(c, c, s * 0.31),
            fill="",
            outline=self.colors["primary"],
            width=max(1, int(s * 0.014)),
            joinstyle=tk.ROUND,
        )

        # Stylized M with crisp strokes.
        m = [
            s * 0.26, s * 0.60,
            s * 0.26, s * 0.36,
            s * 0.40, s * 0.51,
            s * 0.50, s * 0.38,
            s * 0.60, s * 0.51,
            s * 0.74, s * 0.36,
            s * 0.74, s * 0.60,
        ]
        self.create_line(m, fill=self.colors["primary"], width=max(10, int(s * 0.075)), capstyle=tk.ROUND, joinstyle=tk.ROUND)
        self.create_line(m, fill=self.colors["cyan_soft"], width=max(5, int(s * 0.04)), capstyle=tk.ROUND, joinstyle=tk.ROUND)

        self.create_text(
            s * 0.50,
            s * 0.74,
            text=">_",
            fill=self.colors["glow_cyan"],
            font=("DejaVu Sans Mono", max(12, int(s * 0.13)), "bold"),
        )


class MasonBrandBanner(tk.Canvas):
    """Compact combined hex logo + Mason Command Center wordmark.

    This banner is intentionally built from separate vector elements so the
    wordmark stays sharp and does not clip on Linux, Windows, or high-DPI
    display scaling.
    """

    def __init__(self, master, width: int = 272, height: int = 122) -> None:
        self.colors = ThemeService.colors()
        super().__init__(
            master,
            width=width,
            height=height,
            bg=self.colors["sidebar_bg"],
            highlightthickness=0,
            bd=0,
        )
        self.width = width
        self.height = height
        self._draw()

    def _hex_points(self, cx: float, cy: float, radius: float) -> list[float]:
        pts: list[float] = []
        for index in range(6):
            angle = math.radians(60 * index - 30)
            pts.extend((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        return pts

    def _draw_hex_mark(self, cx: int, cy: int, size: int) -> None:
        """Draw the logo mark with all strokes inside the canvas bounds."""
        for radius, color, line_width in [
            (size * 0.42, self.colors["primary_dim"], 6),
            (size * 0.385, self.colors["cyan_dim"], 4),
        ]:
            self.create_polygon(
                self._hex_points(cx, cy, radius),
                fill="",
                outline=color,
                width=line_width,
                joinstyle=tk.ROUND,
            )

        self.create_polygon(
            self._hex_points(cx, cy, size * 0.35),
            fill=self.colors["panel_bg"],
            outline=self.colors["glow_cyan"],
            width=3,
            joinstyle=tk.ROUND,
        )
        self.create_polygon(
            self._hex_points(cx, cy, size * 0.27),
            fill="",
            outline=self.colors["primary"],
            width=2,
            joinstyle=tk.ROUND,
        )

        s = size
        ox = cx - s / 2
        oy = cy - s / 2
        m = [
            ox + s * 0.28, oy + s * 0.58,
            ox + s * 0.28, oy + s * 0.38,
            ox + s * 0.40, oy + s * 0.50,
            ox + s * 0.50, oy + s * 0.39,
            ox + s * 0.60, oy + s * 0.50,
            ox + s * 0.72, oy + s * 0.38,
            ox + s * 0.72, oy + s * 0.58,
        ]
        self.create_line(
            m,
            fill=self.colors["primary"],
            width=max(6, int(s * 0.06)),
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
        )
        self.create_line(
            m,
            fill=self.colors["cyan_soft"],
            width=max(3, int(s * 0.032)),
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
        )
        self.create_text(
            cx,
            oy + s * 0.72,
            text=">_",
            fill=self.colors["glow_cyan"],
            font=("DejaVu Sans Mono", max(9, int(s * 0.11)), "bold"),
        )

    def _draw(self) -> None:
        w, h = self.width, self.height

        # Compact angled glass plate. All x coordinates stay within the sidebar.
        plate = [
            8, 18,
            w - 18, 18,
            w - 4, 34,
            w - 4, 78,
            w - 24, 98,
            12, 98,
            4, 88,
            4, 28,
        ]
        self.create_polygon(
            plate,
            fill=self.colors["dark_glass"],
            outline=self.colors["primary_dim"],
            width=2,
            joinstyle=tk.ROUND,
        )

        # Cyan tech accent lines.
        self.create_line(18, 98, 104, 98, fill=self.colors["glow_cyan"], width=2)
        self.create_line(w - 40, 18, w - 18, 18, fill=self.colors["glow_cyan"], width=2)
        self.create_line(w - 4, 34, w - 4, 66, fill=self.colors["glow_cyan"], width=1)

        # Left logo + right wordmark, tuned for SIDEBAR_WIDTH=300.
        self._draw_hex_mark(62, 60, 88)
        self.create_text(
            116,
            49,
            text="MASON",
            fill=self.colors["text"],
            anchor="w",
            font=("DejaVu Sans", 22, "bold"),
        )
        self.create_text(
            117,
            75,
            text="COMMAND CENTER",
            fill=self.colors["glow_cyan"],
            anchor="w",
            font=("DejaVu Sans", 10, "bold"),
        )
