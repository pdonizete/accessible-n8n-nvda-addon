# -*- coding: utf-8 -*-
"""
Local n8n server process controller.
Allows starting, checking, viewing logs, and stopping the local n8n instance
directly from NVDA.
"""

import os
import sys
import socket
import subprocess
import threading
import time
from typing import Tuple, List, Optional


class LocalServerManager:
    """Manages the lifecycle of a local n8n instance process."""

    def __init__(self, host: str = "127.0.0.1", port: int = 5678):
        self.host = host
        self.port = port
        self.process: Optional[subprocess.Popen] = None
        self.log_lines: List[str] = []
        self.max_log_lines = 300
        self._reader_thread: Optional[threading.Thread] = None

    def is_port_open(self, host: Optional[str] = None, port: Optional[int] = None, timeout: float = 1.0) -> bool:
        """Check if target host and port is accepting TCP connections."""
        target_host = host or self.host
        target_port = port or self.port
        if target_host in ("localhost", "127.0.0.1"):
            target_host = "127.0.0.1"

        try:
            with socket.create_connection((target_host, target_port), timeout=timeout):
                return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False

    def get_status(self) -> Tuple[bool, str]:
        """Return boolean active state and descriptive string."""
        if self.is_port_open():
            pid_info = f" (Managed PID: {self.process.pid})" if self.process and self.process.poll() is None else ""
            return True, f"n8n is running and reachable on {self.host}:{self.port}{pid_info}"
        else:
            if self.process and self.process.poll() is None:
                return False, f"n8n process started (PID: {self.process.pid}), but port {self.port} is not ready yet."
            return False, f"n8n is stopped on {self.host}:{self.port}."

    def start_server(self, launch_cmd: Optional[str] = None) -> Tuple[bool, str]:
        """Launch n8n in a background process."""
        if self.is_port_open():
            return True, f"n8n is already running on {self.host}:{self.port}."

        if self.process and self.process.poll() is None:
            return True, "n8n process is already starting..."

        # Determine launch command
        # On Windows, try npx n8n or n8n.cmd
        if not launch_cmd:
            if sys.platform == "win32":
                launch_cmd = "npx --yes n8n"
            else:
                launch_cmd = "npx --yes n8n"

        self.log_lines.append(f"[{time.strftime('%H:%M:%S')}] Starting local n8n with command: {launch_cmd}")

        try:
            # CREATE_NO_WINDOW on Windows to prevent sudden popup window stealing focus
            creationflags = 0
            if sys.platform == "win32":
                creationflags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0x08000000

            self.process = subprocess.Popen(
                launch_cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=creationflags
            )

            # Start background thread to capture server output
            self._reader_thread = threading.Thread(target=self._capture_output, daemon=True)
            self._reader_thread.start()

            return True, f"n8n launch initiated with PID {self.process.pid}. It will become reachable at http://{self.host}:{self.port} shortly."
        except Exception as e:
            err_msg = f"Failed to launch n8n: {str(e)}"
            self.log_lines.append(f"[{time.strftime('%H:%M:%S')}] ERROR: {err_msg}")
            return False, err_msg

    def _capture_output(self):
        """Continuously read process stdout/stderr into rolling log buffer."""
        if not self.process or not self.process.stdout:
            return
        try:
            for line in iter(self.process.stdout.readline, ""):
                if not line:
                    break
                clean_line = line.strip()
                if clean_line:
                    self.log_lines.append(f"[{time.strftime('%H:%M:%S')}] {clean_line}")
                    if len(self.log_lines) > self.max_log_lines:
                        self.log_lines.pop(0)
        except Exception:
            pass

    def stop_server(self) -> Tuple[bool, str]:
        """Terminate the running local n8n instance."""
        if self.process and self.process.poll() is None:
            try:
                if sys.platform == "win32":
                    subprocess.run(f"taskkill /F /T /PID {self.process.pid}", shell=True, capture_output=True)
                else:
                    self.process.terminate()
                self.process = None
                self.log_lines.append(f"[{time.strftime('%H:%M:%S')}] n8n process terminated.")
                return True, "n8n process was stopped."
            except Exception as e:
                return False, f"Failed to stop n8n process: {str(e)}"
        elif self.is_port_open():
            return False, f"n8n is running on port {self.port} as an external service or Docker container. Stop it from your terminal or Docker dashboard."
        else:
            return True, "n8n is already stopped."

    def get_recent_logs(self, line_count: int = 50) -> str:
        """Return the most recent log entries formatted as text."""
        if not self.log_lines:
            return "No server logs recorded yet."
        return "\n".join(self.log_lines[-line_count:])
