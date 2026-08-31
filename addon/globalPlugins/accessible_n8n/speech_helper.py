# -*- coding: utf-8 -*-
"""
Accessible speech and tone output helpers for NVDA and standalone environments.
"""

import sys

try:
    import ui
    import speech
    import tones
    HAS_NVDA = True
except ImportError:
    HAS_NVDA = False


def speak(message, priority=None):
    """
    Announce a message through NVDA speech synthesizer or console fallback.
    """
    if HAS_NVDA:
        ui.message(str(message))
    else:
        print(f"[SPEECH] {message}")


def play_success_sound():
    """Play a short rising chime indicating successful action."""
    if HAS_NVDA:
        try:
            tones.beep(523, 60)  # C5
            tones.beep(659, 60)  # E5
            tones.beep(784, 100) # G5
        except Exception:
            pass


def play_error_sound():
    """Play a low error tone indicating failure."""
    if HAS_NVDA:
        try:
            tones.beep(220, 150) # A3
            tones.beep(165, 200) # E3
        except Exception:
            pass


def play_progress_sound():
    """Play a quick neutral tick for background progress."""
    if HAS_NVDA:
        try:
            tones.beep(440, 40)
        except Exception:
            pass
