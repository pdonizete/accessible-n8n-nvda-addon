# -*- coding: utf-8 -*-
"""
Accessible Node Configuration Dialog.
Presents accessible controls for configuring node parameters, expressions, and credentials.
"""

import json
try:
    import wx
except ImportError:
    wx = None

try:
    from ..node_catalog import get_node_definition
    from ..workflow_builder import Node
    from ..speech_helper import speak
except (ImportError, ValueError):
    from node_catalog import get_node_definition
    from workflow_builder import Node
    from speech_helper import speak


class NodeConfigDialog:
    """wx.Dialog for editing parameters of an n8n node."""

    def __init__(self, parent, node: Node):
        if not wx:
            return
        self.node = node
        self.definition = get_node_definition(node.type)
        self.field_controls = {}

        self.dialog = wx.Dialog(
            parent,
            title=f"Configure Node: {node.name} ({self.definition.get('name', node.type)})",
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
        )

        self._init_ui()

    def _init_ui(self):
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Node Name
        name_sizer = wx.BoxSizer(wx.HORIZONTAL)
        name_label = wx.StaticText(self.dialog, label="&Node Name:")
        self.name_ctrl = wx.TextCtrl(self.dialog, value=self.node.name)
        name_sizer.Add(name_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 8)
        name_sizer.Add(self.name_ctrl, 1, wx.EXPAND)
        main_sizer.Add(name_sizer, 0, wx.EXPAND | wx.ALL, 8)

        # Node Description
        desc_text = self.definition.get("description", "")
        if desc_text:
            desc_label = wx.StaticText(self.dialog, label=f"Info: {desc_text}")
            desc_label.Wrap(450)
            main_sizer.Add(desc_label, 0, wx.ALL, 8)

        # Parameter fields from definition
        fields = self.definition.get("fields", [])
        if fields:
            fields_box = wx.StaticBox(self.dialog, label="Parameters")
            fields_sizer = wx.StaticBoxSizer(fields_box, wx.VERTICAL)

            for fld in fields:
                key = fld["key"]
                label_text = fld.get("label", key)
                fld_type = fld.get("type", "string")
                current_val = self.node.parameters.get(key, fld.get("default", ""))

                row_sizer = wx.BoxSizer(wx.VERTICAL)
                field_label = wx.StaticText(self.dialog, label=f"{label_text}:")
                row_sizer.Add(field_label, 0, wx.BOTTOM, 2)

                if fld_type == "choice":
                    choices = fld.get("choices", [])
                    ctrl = wx.Choice(self.dialog, choices=choices)
                    if str(current_val) in choices:
                        ctrl.SetStringSelection(str(current_val))
                    elif choices:
                        ctrl.SetSelection(0)
                elif fld_type == "text":
                    ctrl = wx.TextCtrl(
                        self.dialog,
                        value=str(current_val) if current_val is not None else "",
                        style=wx.TE_MULTILINE | wx.TE_PROCESS_TAB,
                        size=(-1, 100)
                    )
                elif fld_type == "boolean":
                    ctrl = wx.CheckBox(self.dialog, label=label_text)
                    ctrl.SetValue(bool(current_val))
                else: # string / number
                    ctrl = wx.TextCtrl(
                        self.dialog,
                        value=str(current_val) if current_val is not None else ""
                    )

                self.field_controls[key] = (ctrl, fld_type)
                row_sizer.Add(ctrl, 1 if fld_type == "text" else 0, wx.EXPAND | wx.BOTTOM, 6)
                fields_sizer.Add(row_sizer, 1 if fld_type == "text" else 0, wx.EXPAND | wx.ALL, 4)

            main_sizer.Add(fields_sizer, 1, wx.EXPAND | wx.ALL, 8)
        else:
            # Raw JSON parameters fallback
            raw_box = wx.StaticBox(self.dialog, label="Node Parameters (Raw JSON)")
            raw_sizer = wx.StaticBoxSizer(raw_box, wx.VERTICAL)
            raw_label = wx.StaticText(self.dialog, label="&Parameters JSON:")
            raw_sizer.Add(raw_label, 0, wx.BOTTOM, 4)

            formatted_json = json.dumps(self.node.parameters, indent=2)
            self.raw_params_ctrl = wx.TextCtrl(
                self.dialog,
                value=formatted_json,
                style=wx.TE_MULTILINE | wx.TE_PROCESS_TAB,
                size=(-1, 150)
            )
            raw_sizer.Add(self.raw_params_ctrl, 1, wx.EXPAND)
            main_sizer.Add(raw_sizer, 1, wx.EXPAND | wx.ALL, 8)

        # Disabled status checkbox
        self.disabled_chk = wx.CheckBox(self.dialog, label="&Disable this node during execution")
        self.disabled_chk.SetValue(self.node.disabled)
        main_sizer.Add(self.disabled_chk, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        # Standard dialog buttons
        btn_sizer = self.dialog.CreateButtonSizer(wx.OK | wx.CANCEL)
        main_sizer.Add(btn_sizer, 0, wx.ALIGN_RIGHT | wx.ALL, 8)

        self.dialog.SetSizerAndFit(main_sizer)
        self.dialog.SetMinSize((480, 400))
        self.name_ctrl.SetFocus()

    def ShowModal(self):
        if not wx or not self.dialog:
            return 0
        res = self.dialog.ShowModal()
        if res == wx.ID_OK:
            self._save_values()
        self.dialog.Destroy()
        return res

    def _save_values(self):
        # Update name
        new_name = self.name_ctrl.GetValue().strip()
        if new_name:
            self.node.name = new_name

        self.node.disabled = self.disabled_chk.GetValue()

        # Update fields
        if self.field_controls:
            for key, (ctrl, fld_type) in self.field_controls.items():
                if fld_type == "choice":
                    self.node.parameters[key] = ctrl.GetStringSelection()
                elif fld_type == "boolean":
                    self.node.parameters[key] = ctrl.GetValue()
                else:
                    self.node.parameters[key] = ctrl.GetValue()
        elif hasattr(self, "raw_params_ctrl"):
            try:
                parsed = json.loads(self.raw_params_ctrl.GetValue())
                self.node.parameters = parsed
            except Exception:
                speak("Warning: Invalid JSON in parameters. Kept previous parameters.")
