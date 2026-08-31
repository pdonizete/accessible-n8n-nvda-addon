# -*- coding: utf-8 -*-
"""
Accessible n8n NVDA Global Plugin.
Provides accessible shortcuts, local server background trigger, and tools menu integration.
"""

import sys
import os

try:
    import globalPluginHandler
    import gui
    import wx
    import scriptHandler
    import ui
    HAS_NVDA = True
except ImportError:
    HAS_NVDA = False

from .ui.main_dialog import AccessibleN8nMainDialog
from .api_client import N8nApiClient
from .credential_hub import CredentialHub
from .server_manager import LocalServerManager
from .speech_helper import speak, play_success_sound, play_error_sound


if HAS_NVDA:
    class GlobalPlugin(globalPluginHandler.GlobalPlugin):
        """NVDA Global Plugin enabling full accessible control over n8n workflows."""

        scriptCategory = "Accessible n8n"

        def __init__(self):
            super().__init__()
            self.menu_item = None
            self.server_menu_item = None
            self.server_mgr = LocalServerManager()
            self._create_menu()

        def _create_menu(self):
            """Add accessible n8n actions to NVDA Tools menu."""
            try:
                self.tools_menu = gui.mainFrame.sysTrayIcon.toolsMenu
                self.menu_item = self.tools_menu.Append(
                    wx.ID_ANY,
                    "&Accessible n8n Workflow Manager...\tNVDA+Shift+N",
                    "Manage, build, and monitor n8n workflows"
                )
                self.server_menu_item = self.tools_menu.Append(
                    wx.ID_ANY,
                    "&Start / Check Local n8n Server\tNVDA+Shift+Alt+S",
                    "Start local n8n server in the background without terminal"
                )
                gui.mainFrame.sysTrayIcon.Bind(wx.EVT_MENU, self.on_open_manager, self.menu_item)
                gui.mainFrame.sysTrayIcon.Bind(wx.EVT_MENU, self.on_trigger_server, self.server_menu_item)
            except Exception as e:
                pass

        def terminate(self):
            """Clean up menu item on add-on disable/unload."""
            try:
                if self.menu_item and self.tools_menu:
                    self.tools_menu.Remove(self.menu_item)
                if self.server_menu_item and self.tools_menu:
                    self.tools_menu.Remove(self.server_menu_item)
            except Exception:
                pass
            super().terminate()

        def on_open_manager(self, evt=None):
            """Display the accessible n8n manager window."""
            try:
                gui.mainFrame.prePopup()
                dlg = AccessibleN8nMainDialog(gui.mainFrame)
                dlg.ShowModal()
                gui.mainFrame.postPopup()
            except Exception as e:
                play_error_sound()
                speak(f"Error opening Accessible n8n: {str(e)}")

        def on_trigger_server(self, evt=None):
            """Start or verify local n8n server in the background."""
            is_open = self.server_mgr.is_port_open()
            if is_open:
                play_success_sound()
                speak("Local n8n server is already running and ready on localhost:5678.")
            else:
                self.server_mgr.start_server()

        @scriptHandler.script(
            description="Opens the Accessible n8n Workflow Manager dialog.",
            gesture="kb:NVDA+shift+n"
        )
        def script_openManager(self, gesture):
            self.on_open_manager()

        @scriptHandler.script(
            description="Starts or checks the local n8n background server with zero terminal interaction.",
            gesture="kb:NVDA+shift+alt+s"
        )
        def script_startServer(self, gesture):
            self.on_trigger_server()

        @scriptHandler.script(
            description="Speaks current n8n server connectivity and status.",
            gesture="kb:NVDA+shift+alt+n"
        )
        def script_quickStatus(self, gesture):
            hub = CredentialHub()
            api = N8nApiClient(base_url=hub.get_n8n_url(), api_key=hub.get_n8n_api_key())
            success, msg = api.test_connection()
            if success:
                play_success_sound()
                speak(f"n8n Online: {msg}")
            else:
                play_error_sound()
                speak(f"n8n Alert: {msg}. Press NVDA+Shift+Alt+S to start local server.")

else:
    # Standalone execution entry point for testing outside NVDA
    def launch_standalone():
        import wx
        app = wx.App()
        dlg = AccessibleN8nMainDialog()
        dlg.ShowModal()
        app.MainLoop()

    if __name__ == "__main__":
        launch_standalone()
