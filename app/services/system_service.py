"""System information service for Mason Command Center."""

from __future__ import annotations

import os
import platform
import shutil
import socket
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import psutil


@dataclass(frozen=True)
class SystemSnapshot:
    """Current machine resource snapshot."""

    cpu_percent: int
    ram_percent: int
    disk_percent: int
    ram_used_gb: float
    ram_total_gb: float
    disk_used_gb: float
    disk_total_gb: float
    battery_percent: int | None
    battery_plugged: bool | None
    uptime: str
    hostname: str
    os_name: str
    python_version: str
    git_version: str
    docker_status: str
    ollama_status: str
    internet_status: str
    active_processes: int


class SystemService:
    """Provides live system usage and developer environment information."""

    @staticmethod
    def get_snapshot() -> SystemSnapshot:
        """Return a complete system snapshot."""
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage(str(Path.home()))
        battery = psutil.sensors_battery()

        return SystemSnapshot(
            cpu_percent=round(psutil.cpu_percent(interval=0.1)),
            ram_percent=round(memory.percent),
            disk_percent=round(disk.percent),
            ram_used_gb=round(memory.used / (1024**3), 1),
            ram_total_gb=round(memory.total / (1024**3), 1),
            disk_used_gb=round(disk.used / (1024**3), 1),
            disk_total_gb=round(disk.total / (1024**3), 1),
            battery_percent=None if battery is None else round(battery.percent),
            battery_plugged=None if battery is None else battery.power_plugged,
            uptime=SystemService.get_uptime(),
            hostname=socket.gethostname(),
            os_name=f"{platform.system()} {platform.release()}",
            python_version=platform.python_version(),
            git_version=SystemService.get_command_version("git", ["git", "--version"]),
            docker_status=SystemService.get_command_status("docker", ["docker", "info"]),
            ollama_status=SystemService.get_ollama_status(),
            internet_status=SystemService.get_internet_status(),
            active_processes=len(psutil.pids()),
        )

    @staticmethod
    def get_usage_summary() -> dict[str, float]:
        """Return CPU, RAM, and disk usage percentages as a dictionary."""
        snapshot = SystemService.get_snapshot()
        return {
            "cpu": snapshot.cpu_percent,
            "ram": snapshot.ram_percent,
            "disk": snapshot.disk_percent,
        }

    @staticmethod
    def get_uptime() -> str:
        """Return a friendly system uptime string."""
        seconds = int(time.time() - psutil.boot_time())
        days, remainder = divmod(seconds, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, _ = divmod(remainder, 60)

        if days:
            return f"{days}d {hours}h {minutes}m"
        if hours:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"

    @staticmethod
    def get_command_version(command_name: str, command: list[str]) -> str:
        """Return a command version string, or Not installed."""
        if shutil.which(command_name) is None:
            return "Not installed"

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            output = (result.stdout or result.stderr).strip()
            return output.splitlines()[0] if output else "Installed"
        except Exception:
            return "Unavailable"

    @staticmethod
    def get_command_status(command_name: str, command: list[str]) -> str:
        """Return a simple service/tool status."""
        if shutil.which(command_name) is None:
            return "Not installed"

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            return "Running" if result.returncode == 0 else "Installed"
        except Exception:
            return "Unavailable"

    @staticmethod
    def get_ollama_status() -> str:
        """Return Ollama availability without crashing if it is offline."""
        if shutil.which("ollama") is None:
            return "Not installed"

        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            return "Running" if result.returncode == 0 else "Installed"
        except Exception:
            return "Unavailable"

    @staticmethod
    def get_internet_status() -> str:
        """Return a quick internet connectivity status."""
        try:
            socket.create_connection(("1.1.1.1", 53), timeout=1.5).close()
            return "Online"
        except OSError:
            return "Offline"

    @staticmethod
    def get_python_executable() -> str:
        """Return the active Python executable path."""
        return sys.executable

    @staticmethod
    def get_current_environment() -> str:
        """Return the virtual environment name when available."""
        venv = os.environ.get("VIRTUAL_ENV")
        if not venv:
            return "System Python"
        return Path(venv).name
