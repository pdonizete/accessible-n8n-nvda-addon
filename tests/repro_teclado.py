#!/usr/bin/env python3
"""
Reproduce the reported bug: no key and no Tab inside the add-on dialog.

The earlier test called the handler method directly, so it never went
through the real event system. This one sends real key events.
"""
import os
import sys
import traceback

HERE = os.path.abspath(os.path.dirname(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "addon", "globalPlugins", "accessible_n8n"))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "ui"))

import wx
from main_dialog import AccessibleN8nMainDialog

print("=== 1. as constantes do wx existem? ===")
for name in ("ACCEL_ALT", "ACCEL_CTRL", "ACCEL_NORMAL", "WXK_F5", "WXK_TAB"):
    print("  wx.%-12s ->" % name, getattr(wx, name, "AUSENTE!"))

app = wx.App(False)
frame = wx.Frame(None)
dlg = AccessibleN8nMainDialog(frame)
dlg.api = None
dlg.dialog.Show()
dlg.dialog.Layout()
app.ProcessPendingEvents()
wx.Yield()

print("\n=== 2. o handler levanta excecao com um evento real? ===")
key_event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
key_event.SetKeyCode(ord("a"))
try:
    result = dlg._on_char_hook(key_event)
    print("  handler retornou:", result, "(sem excecao)")
except Exception:
    print("  EXCECAO NO HANDLER:")
    traceback.print_exc()

print("\n=== 3. Tab move o foco COM o char hook ligado? ===")


def focus_name():
    w = wx.Window.FindFocus()
    if w is None:
        return "NENHUM"
    try:
        label = w.GetLabel()
    except Exception:
        label = ""
    return "%s / %s" % (w.GetClassName(), (label or w.GetName() or "")[:30])


def press_tab():
    """Send a real Tab key event to the focused window."""
    focused = wx.Window.FindFocus()
    if focused is None:
        focused = dlg.dialog
    ev = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
    ev.SetKeyCode(wx.WXK_TAB)
    ev.SetEventType(wx.wxEVT_KEY_DOWN)
    wx.PostEvent(focused, ev)
    app.ProcessPendingEvents()
    wx.Yield()


print("  foco inicial:", focus_name())
for i in range(4):
    press_tab()
    print("  depois do Tab %d:" % (i + 1), focus_name())

print("\n=== 4. Tab move o foco SEM o char hook? ===")
dlg.dialog.Unbind(wx.EVT_CHAR_HOOK, handler=dlg._on_char_hook)
dlg.dialog.SetFocus()
app.ProcessPendingEvents()
wx.Yield()
print("  foco inicial:", focus_name())
for i in range(4):
    press_tab()
    print("  depois do Tab %d:" % (i + 1), focus_name())

dlg.dialog.Destroy()
frame.Destroy()
app.Destroy()
