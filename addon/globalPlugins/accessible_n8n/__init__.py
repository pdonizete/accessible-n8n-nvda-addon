# -*- coding: utf-8 -*-
"""
Accessible n8n NVDA Global Plugin.
Provides accessible shortcuts and tools menu integration for managing n8n workflows.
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
from .speech_helper import speak, play_success_sound, play_error_sound


if HAS_NVDA:
    class GlobalPlugin(globalPluginHandler.GlobalPlugin):
        """NVDA Global Plugin enabling full accessible control over n8n workflows."""

        scriptCategory = "Accessible n8n"

        def __init__(self):
            super().__init__()
            self.menu_item = None
            self._create_menu()

        def _create_menu(self):
            """Add 'Accessible n8n Workflow Manager...' to NVDA Tools menu."""
            try:
                self.tools_menu = gui.mainFrame.sysTrayIcon.toolsMenu
                self.menu_item = self.tools_menu.Append(
                    wx.ID_ANY,
                    "&Accessible n8n Workflow Manager...\tNVDA+Shift+N",
                    "Manage, build, and monitor n8n workflows"
                )
                gui.mainFrame.sysTrayIcon.Bind(wx.EVT_MENU, self.on_open_manager, self.menu_item)
            except Exception as e:
                pass

        def terminate(self):
            """Clean up menu item on add-on disable/unload."""
            try:
                if self.menu_item and self.tools_menu:
                    self.tools_menu.Remove(self.menu_item)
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

        @scriptHandler.script(
            description="Opens the Accessible n8n Workflow Manager dialog.",
            gesture="kb:NVDA+shift+n"
        )
        def script_openManager(self, gesture):
            self.on_open_manager()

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
                speak(f"n8n Alert: {msg}")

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
