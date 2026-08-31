# -*- coding: utf-8 -*-
"""
Accessible Execution Viewer and Log Inspector for n8n.
Displays execution runs, node execution states, input/output JSON payloads,
and error messages in an accessible format for screen readers.
"""

import json
try:
    import wx
except ImportError:
    wx = None

from typing import Dict, Any

try:
    from ..speech_helper import speak, play_success_sound
except (ImportError, ValueError):
    from speech_helper import speak, play_success_sound


class ExecutionViewerDialog:
    """Dialog to inspect full details of an n8n execution."""

    def __init__(self, parent, execution_data: Dict[str, Any]):
        if not wx:
            return
        self.execution = execution_data
        self.dialog = wx.Dialog(
            parent,
            title=f"Execution Details: #{self.execution.get('id', 'Unknown')}",
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
        )
        self.dialog.SetMinSize((650, 500))
        self._init_ui()

    def _init_ui(self):
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Meta summary
        exec_id = self.execution.get("id", "N/A")
        status = "Finished (Success)" if self.execution.get("finished") and not self.execution.get("stoppedAt") is None else "Status: In progress or with errors"
        if self.execution.get("status"):
            status = self.execution.get("status").capitalize()

        mode = self.execution.get("mode", "manual")
        started = self.execution.get("startedAt", "N/A")
        stopped = self.execution.get("stoppedAt", "N/A")

        summary_text = (
            f"Execution ID: {exec_id} | Status: {status} | Mode: {mode}\n"
            f"Started: {started} | Finished: {stopped}"
        )
        summary_ctrl = wx.StaticText(self.dialog, label=summary_text)
        main_sizer.Add(summary_ctrl, 0, wx.ALL, 10)

        # Splitter or horizontal layout for Nodes list and Node Output Data
        content_sizer = wx.BoxSizer(wx.HORIZONTAL)

        # Left: Nodes list
        left_box = wx.StaticBox(self.dialog, label="Executed Nodes")
        left_sizer = wx.StaticBoxSizer(left_box, wx.VERTICAL)

        nodes_label = wx.StaticText(self.dialog, label="&Select Node to view output:")
        left_sizer.Add(nodes_label, 0, wx.BOTTOM, 4)

        self.nodes_list = wx.ListBox(self.dialog, style=wx.LB_SINGLE)
        self.nodes_list.Bind(wx.EVT_LISTBOX, self._on_node_selected)
        left_sizer.Add(self.nodes_list, 1, wx.EXPAND)
        content_sizer.Add(left_sizer, 1, wx.EXPAND | wx.RIGHT, 8)

        # Right: Node details & JSON output
        right_box = wx.StaticBox(self.dialog, label="Node Output & Data")
        right_sizer = wx.StaticBoxSizer(right_box, wx.VERTICAL)

        out_label = wx.StaticText(self.dialog, label="&Output JSON / Logs:")
        right_sizer.Add(out_label, 0, wx.BOTTOM, 4)

        self.output_text = wx.TextCtrl(
            self.dialog,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_PROCESS_TAB
        )
        right_sizer.Add(self.output_text, 1, wx.EXPAND | wx.BOTTOM, 6)

        # Action buttons for right pane
        btn_pane_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.copy_btn = wx.Button(self.dialog, label="&Copy Output JSON")
        self.copy_btn.Bind(wx.EVT_BUTTON, self._on_copy_output)
        btn_pane_sizer.Add(self.copy_btn, 0, wx.RIGHT, 6)

        self.copy_all_btn = wx.Button(self.dialog, label="Copy &Full Execution JSON")
        self.copy_all_btn.Bind(wx.EVT_BUTTON, self._on_copy_all)
        btn_pane_sizer.Add(self.copy_all_btn, 0)

        right_sizer.Add(btn_pane_sizer, 0, wx.EXPAND)
        content_sizer.Add(right_sizer, 2, wx.EXPAND)

        main_sizer.Add(content_sizer, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        # Bottom Close button
        close_btn = wx.Button(self.dialog, wx.ID_CLOSE, label="&Close")
        close_btn.Bind(wx.EVT_BUTTON, lambda evt: self.dialog.EndModal(wx.ID_OK))
        main_sizer.Add(close_btn, 0, wx.ALIGN_RIGHT | wx.RIGHT | wx.BOTTOM, 10)

        self._populate_nodes()
        self.dialog.SetSizer(main_sizer)
        self.nodes_list.SetFocus()

    def _populate_nodes(self):
        self.run_data = self.execution.get("data", {}).get("resultData", {}).get("runData", {})
        if not self.run_data:
            self.nodes_list.Append("No detailed node run data in this execution.")
            self.output_text.SetValue(json.dumps(self.execution, indent=2))
            return

        for node_name, runs in self.run_data.items():
            run_count = len(runs)
            first_run = runs[0] if runs else {}
            has_error = "error" in first_run
            status_text = "ERROR" if has_error else "SUCCESS"
            label = f"{node_name} [{status_text}] ({run_count} run{'s' if run_count > 1 else ''})"
            self.nodes_list.Append(label, clientData=node_name)

        if self.nodes_list.GetCount() > 0:
            self.nodes_list.SetSelection(0)
            self._display_selected_node()

    def _on_node_selected(self, event):
        self._display_selected_node()

    def _display_selected_node(self):
        sel = self.nodes_list.GetSelection()
        if sel == wx.NOT_FOUND:
            return
        node_name = self.nodes_list.GetClientData(sel)
        if not node_name or node_name not in self.run_data:
            return

        node_runs = self.run_data[node_name]
        formatted = json.dumps(node_runs, indent=2)
        self.output_text.SetValue(formatted)
        speak(f"Viewing output data for node {node_name}")

    def _on_copy_output(self, event):
        txt = self.output_text.GetValue()
        if wx.TheClipboard.Open():
            wx.TheClipboard.SetData(wx.TextDataObject(txt))
            wx.TheClipboard.Close()
            play_success_sound()
            speak("Node output JSON copied to clipboard.")

    def _on_copy_all(self, event):
        all_json = json.dumps(self.execution, indent=2)
        if wx.TheClipboard.Open():
            wx.TheClipboard.SetData(wx.TextDataObject(all_json))
            wx.TheClipboard.Close()
            play_success_sound()
            speak("Full execution JSON copied to clipboard.")

    def ShowModal(self):
        if not wx or not self.dialog:
            return 0
        res = self.dialog.ShowModal()
        self.dialog.Destroy()
        return res
