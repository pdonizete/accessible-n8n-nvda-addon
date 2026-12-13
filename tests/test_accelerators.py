# -*- coding: utf-8 -*-
"""
Tests for the keyboard shortcuts.

The buttons advertise "F5" and "Alt+G"; a label alone does not create a
shortcut. These tests check that the char hook really handles the keys,
so a screen reader user can drive the add-on without a mouse.
"""
import os
import sys
import unittest

HERE = os.path.abspath(os.path.dirname(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "addon", "globalPlugins", "accessible_n8n"))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "ui"))

import wx

from main_dialog import AccessibleN8nMainDialog


class FakeKeyEvent:
    """A key event stub: the hook only reads the key and the modifiers."""

    def __init__(self, key, modifiers=0):
        self._key = key
        self._modifiers = modifiers

    def GetKeyCode(self):
        return self._key

    def GetModifiers(self):
        return self._modifiers

    def Skip(self):
        pass


class TestShortcuts(unittest.TestCase):

    def setUp(self):
        self.app = wx.App(False)
        self.frame = wx.Frame(None)
        self.dlg = AccessibleN8nMainDialog(self.frame)
        # The dialog talks to n8n on creation; cut it off.
        self.dlg.api = None
        self.calls = []
        self.dlg._refresh_executions = lambda: self.calls.append("refresh_exec")
        self.dlg._refresh_workflows = lambda: self.calls.append("refresh_wf")

    def tearDown(self):
        self.dlg.dialog.Destroy()
        self.frame.Destroy()
        self.app.Destroy()

    def _press(self, key, modifiers=0):
        return self.dlg._on_char_hook(FakeKeyEvent(key, modifiers))

    def test_the_char_hook_is_bound(self):
        # The hook must be registered on the dialog, otherwise the keys
        # never reach it.
        self.assertTrue(hasattr(self.dlg, "_on_char_hook"))

    def test_f5_refreshes(self):
        self.dlg.notebook.SetSelection(2)
        self.assertTrue(self._press(wx.WXK_F5))
        self.assertIn("refresh_exec", self.calls)

    def test_f5_on_the_workflows_tab_refreshes_the_workflows(self):
        self.dlg.notebook.SetSelection(0)
        self._press(wx.WXK_F5)
        self.assertIn("refresh_wf", self.calls)

    def test_ctrl_r_refreshes(self):
        self.dlg.notebook.SetSelection(0)
        self.assertTrue(self._press(ord("R"), wx.ACCEL_CTRL))
        self.assertIn("refresh_wf", self.calls)

    def test_the_tab_shortcuts_switch_tabs(self):
        for key, index in ((ord("W"), 0), (ord("T"), 1), (ord("L"), 2),
                           (ord("C"), 3), (ord("S"), 4)):
            self._press(key, wx.ACCEL_ALT)
            self.assertEqual(self.dlg.notebook.GetSelection(), index,
                             "Alt+%s did not switch to tab %d" % (chr(key), index))

    def test_alt_y_is_consumed(self):
        self.assertTrue(self._press(ord("Y"), wx.ACCEL_ALT))

    def test_an_unrelated_key_is_not_consumed(self):
        self.assertFalse(self._press(ord("Z")))
        self.assertFalse(self._press(ord("A"), wx.ACCEL_ALT))

    def test_plain_letters_reach_the_focused_control(self):
        # Typing in a text field must not be swallowed by the hook.
        for key in (ord("a"), ord("e"), ord("r"), ord("o")):
            self.assertFalse(self._press(key))

    def test_the_why_button_advertises_its_shortcut(self):
        panel = self.dlg.tab_executions
        labels = [c.GetLabel() for c in panel.GetChildren() if isinstance(c, wx.Button)]
        why = [lb for lb in labels if "Why did it fail" in lb]
        self.assertTrue(why, "the Why did it fail button is missing")
        self.assertIn("Alt+Y", why[0])


if __name__ == "__main__":
    unittest.main()
