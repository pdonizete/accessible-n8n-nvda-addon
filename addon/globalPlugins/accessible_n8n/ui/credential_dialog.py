# -*- coding: utf-8 -*-
"""
Accessible Credential and API Service Configuration Dialog.
Allows screen reader users to enter and edit API keys, secret tokens, and endpoints.
"""

try:
    import wx
except ImportError:
    wx = None

from typing import Dict, Any

try:
    from ..credential_hub import CredentialHub
    from ..speech_helper import speak, play_success_sound
except (ImportError, ValueError):
    from credential_hub import CredentialHub
    from speech_helper import speak, play_success_sound


class ServiceConfigDialog:
    """Dialog to configure keys and settings for an API service."""

    def __init__(self, parent, service_profile: Dict[str, Any], credential_hub: CredentialHub):
        if not wx:
            return
        self.profile = service_profile
        self.hub = credential_hub
        self.field_inputs = {}

        self.dialog = wx.Dialog(
            parent,
            title=f"Configure {self.profile['name']}",
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
        )
        self._init_ui()

    def _init_ui(self):
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        info_label = wx.StaticText(
            self.dialog,
            label=f"Enter credentials and connection details for {self.profile['name']}:"
        )
        main_sizer.Add(info_label, 0, wx.ALL, 10)

        current_values = self.hub.get_service_credential(self.profile["id"])

        for fld in self.profile.get("fields", []):
            key = fld["key"]
            label_text = fld["label"]
            is_secret = fld.get("secret", False)
            default_val = current_values.get(key, fld.get("default", ""))

            fld_sizer = wx.BoxSizer(wx.VERTICAL)
            fld_label = wx.StaticText(self.dialog, label=f"&{label_text}:")
            fld_sizer.Add(fld_label, 0, wx.BOTTOM, 3)

            style = wx.TE_PASSWORD if is_secret else 0
            ctrl = wx.TextCtrl(self.dialog, value=str(default_val), style=style)
            fld_sizer.Add(ctrl, 0, wx.EXPAND | wx.BOTTOM, 6)

            self.field_inputs[key] = ctrl
            main_sizer.Add(fld_sizer, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        # Buttons
        btn_sizer = self.dialog.CreateButtonSizer(wx.OK | wx.CANCEL)
        main_sizer.Add(btn_sizer, 0, wx.ALIGN_RIGHT | wx.ALL, 10)

        self.dialog.SetSizerAndFit(main_sizer)
        self.dialog.SetMinSize((450, -1))

    def ShowModal(self):
        if not wx or not self.dialog:
            return 0
        res = self.dialog.ShowModal()
        if res == wx.ID_OK:
            self._save()
        self.dialog.Destroy()
        return res

    def _save(self):
        data = {}
        for key, ctrl in self.field_inputs.items():
            data[key] = ctrl.GetValue().strip()

        self.hub.set_service_credential(self.profile["id"], data)
        play_success_sound()
        speak(f"Saved configuration for {self.profile['name']}.")
