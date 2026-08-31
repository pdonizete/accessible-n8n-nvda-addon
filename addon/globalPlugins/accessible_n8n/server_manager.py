# -*- coding: utf-8 -*-
"""
Local n8n server process controller.
Allows starting, checking, viewing logs, and stopping the local n8n instance
directly from NVDA without needing to open a terminal.
"""

import os
import sys
import socket
import subprocess
import threading
import time
import shutil
from typing import Tuple, List, Optional, Callable

try:
    from .speech_helper import speak, play_success_sound, play_error_sound
except (ImportError, ValueError):
    from speech_helper import speak, play_success_sound, play_error_sound


class LocalServerManager:
    """Manages the lifecycle of a local n8n instance process."""

    _instance = None

    def __new__(cls, *args, **kwargs):
        """Singleton to share server manager state across dialogs and keystrokes."""
        if not cls._instance:
            cls._instance = super(LocalServerManager, cls).__new__(cls)
        return cls._instance

    def __init__(self, host: str = "127.0.0.1", port: int = 5678):
        if hasattr(self, "_initialized") and self._initialized:
            return
        self.host = host
        self.port = port
        self.process: Optional[subprocess.Popen] = None
        self.log_lines: List[str] = []
        self.max_log_lines = 400
        self._reader_thread: Optional[threading.Thread] = None
        self._is_starting = False
        self._initialized = True

    def is_port_open(self, host: Optional[str] = None, port: Optional[int] = None, timeout: float = 0.8) -> bool:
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
            pid_info = f" (PID: {self.process.pid})" if self.process and self.process.poll() is None else ""
            return True, f"n8n is running and ready on {self.host}:{self.port}{pid_info}"
        else:
            if self._is_starting or (self.process and self.process.poll() is None):
                return False, f"n8n is currently starting up in the background on port {self.port}..."
            return False, f"n8n is stopped on {self.host}:{self.port}."

    def find_n8n_executable(self) -> str:
        """Locate the best n8n executable or fallback command."""
        # 1. Check direct global n8n in npm path
        user_npm_n8n = os.path.join(os.environ.get("APPDATA", ""), "npm", "n8n.cmd")
        if os.path.exists(user_npm_n8n):
            return f'"{user_npm_n8n}"'

        # 2. Check which/where n8n
        which_n8n = shutil.which("n8n")
        if which_n8n:
            return f'"{which_n8n}"'

        # 3. Fallback to npx
        which_npx = shutil.which("npx")
        if which_npx:
            return f'"{which_npx}" --yes n8n'

        return "npx --yes n8n"

    def start_server(self, launch_cmd: Optional[str] = None, on_ready: Optional[Callable] = None) -> Tuple[bool, str]:
        """Launch n8n in a background process without opening any terminal window."""
        if self.is_port_open():
            msg = f"n8n is already running and accessible at http://{self.host}:{self.port}"
            play_success_sound()
            speak(msg)
            if on_ready:
                on_ready()
            return True, msg

        if self._is_starting:
            msg = "n8n launch is already in progress, please wait a moment..."
            speak(msg)
            return True, msg

        if not launch_cmd:
            launch_cmd = self.find_n8n_executable()

        self._is_starting = True
        self.log_lines.append(f"[{time.strftime('%H:%M:%S')}] Starting local n8n with: {launch_cmd}")
        speak("Starting local n8n server in the background. Please wait a moment...")

        try:
            creationflags = 0
            if sys.platform == "win32":
                # CREATE_NO_WINDOW (0x08000000) prevents any terminal window from appearing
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

            # Start watcher thread to notify once port is open
            watcher = threading.Thread(target=self._wait_for_port_ready, args=(on_ready,), daemon=True)
            watcher.start()

            return True, "n8n server starting in background..."
        except Exception as e:
            self._is_starting = False
            err_msg = f"Failed to start n8n: {str(e)}"
            self.log_lines.append(f"[{time.strftime('%H:%M:%S')}] ERROR: {err_msg}")
            play_error_sound()
            speak(err_msg)
            return False, err_msg

    def _wait_for_port_ready(self, on_ready: Optional[Callable] = None, max_seconds: int = 35):
        """Polls port until n8n is up and announces ready state."""
        start_time = time.time()
        ready = False
        while time.time() - start_time < max_seconds:
            if self.is_port_open():
                ready = True
                break
            # Check if process died prematurely
            if self.process and self.process.poll() is not None:
                break
            time.sleep(0.6)

        self._is_starting = False
        if ready:
            play_success_sound()
            speak(f"n8n local server is now running and ready on localhost {self.port}!")
            if on_ready:
                try:
                    on_ready()
                except Exception:
                    pass
        else:
            play_error_sound()
            speak("n8n did not respond on port 5678. Check local server logs.")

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
                self._is_starting = False
                self.log_lines.append(f"[{time.strftime('%H:%M:%S')}] n8n process terminated.")
                play_success_sound()
                speak("Local n8n server stopped.")
                return True, "n8n process was stopped."
            except Exception as e:
                play_error_sound()
                speak(f"Failed to stop n8n: {str(e)}")
                return False, f"Failed to stop n8n process: {str(e)}"
        elif self.is_port_open():
            msg = f"n8n is running on port {self.port} externally."
            speak(msg)
            return False, msg
        else:
            msg = "n8n is already stopped."
            speak(msg)
            return True, msg

    def get_recent_logs(self, line_count: int = 60) -> str:
        """Return the most recent log entries formatted as text."""
        if not self.log_lines:
            return "No server logs recorded yet."
        return "\n".join(self.log_lines[-line_count:])
