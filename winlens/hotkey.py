"""
Global Hotkey Listener for WinLens.
Uses pynput to capture system-wide keystrokes and bridges events into the Qt Event Loop.
"""

from typing import Callable, Optional
from PyQt6.QtCore import QObject, pyqtSignal
from pynput import keyboard

from .config import DEFAULT_HOTKEY, ALTERNATIVE_HOTKEY, HOTKEY_DISPLAY


class HotkeyBridge(QObject):
    """Qt QObject that emits signals on the main thread when a hotkey is pressed."""
    triggered = pyqtSignal()


class HotkeyManager:
    def __init__(self, callback: Optional[Callable] = None):
        self.bridge = HotkeyBridge()
        if callback:
            self.bridge.triggered.connect(callback)

        self._listener: Optional[keyboard.GlobalHotKeys] = None

    def start(self):
        """Starts the background global hotkey listener thread."""
        if self._listener is not None:
            return

        def on_activate():
            print(f"[HotkeyManager] Global hotkey ({HOTKEY_DISPLAY}) triggered!")
            self.bridge.triggered.emit()

        hotkey_bindings = {
            DEFAULT_HOTKEY: on_activate,
            ALTERNATIVE_HOTKEY: on_activate,
        }

        try:
            self._listener = keyboard.GlobalHotKeys(hotkey_bindings)
            self._listener.daemon = True
            self._listener.start()
            print(f"[HotkeyManager] Registered global hotkey: {HOTKEY_DISPLAY} ({DEFAULT_HOTKEY})")
        except Exception as e:
            print(f"[HotkeyManager] Failed to register global hotkey: {e}")

    def stop(self):
        """Stops the hotkey listener thread."""
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None
