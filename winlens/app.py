"""
Main Application Controller for WinLens.
"""

import sys
import ctypes
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication

from .config import DEFAULT_HOTKEY, ALTERNATIVE_HOTKEY, HOTKEY_DISPLAY
from .ui.main_window import MainWindow
from .ui.overlay import SnippingOverlay
from .ui.tray import WinLensTray, get_app_icon
from .ui.toast import ToastNotification
from .hotkey import HotkeyManager


class WinLensApp:
    def __init__(self, sys_argv=None):
        if sys_argv is None:
            sys_argv = sys.argv

        # Explicit Windows AppUserModelID to ensure Taskbar and System Tray recognition
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Google.WinLens.ScreenUtility.1.0")
        except Exception as e:
            print(f"[WinLens] AppUserModelID notice: {e}")

        # Enable High-DPI support
        if hasattr(Qt.ApplicationAttribute, "AA_EnableHighDpiScaling"):
            QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
        if hasattr(Qt.ApplicationAttribute, "AA_UseHighDpiPixmaps"):
            QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

        self.app = QApplication(sys_argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.app.setApplicationName("WinLens")
        self.app.setApplicationDisplayName("WinLens Utility")
        self.app.setWindowIcon(get_app_icon())

        # Main Visible Dashboard Window
        self.main_window = MainWindow(
            on_snip=self.trigger_snipping,
            on_exit=self.exit_app
        )

        # Snipping Overlay
        self.overlay = SnippingOverlay()

        # Windows System Tray
        self.tray = WinLensTray(
            on_snip_trigger=self.trigger_snipping,
            on_open_dashboard=self.show_main_window,
            on_exit=self.exit_app,
            parent=self.main_window
        )

        # Global Hotkey Manager (Ctrl + Alt + W)
        self.hotkey_mgr = HotkeyManager(callback=self.trigger_snipping)

    def show_main_window(self):
        """Displays and focuses the main dashboard window."""
        self.main_window.show()
        self.main_window.setWindowState(self.main_window.windowState() & ~Qt.WindowState.WindowMinimized | Qt.WindowState.WindowActive)
        self.main_window.raise_()
        self.main_window.activateWindow()

    def trigger_snipping(self):
        """Activates transparent full-screen overlay for crop selection."""
        # Hide main window if visible so it is not in the screenshot
        if self.main_window.isVisible():
            self.main_window.hide()

        QTimer.singleShot(60, self.overlay.start_snipping)

    def exit_app(self):
        """Cleanly releases hotkeys, hides UI elements, and shuts down."""
        print("[WinLens] Shutting down cleanly...")
        self.hotkey_mgr.stop()
        self.tray.hide()
        self.main_window.hide()
        self.overlay.close_overlay()
        self.app.quit()

    def run(self) -> int:
        """Starts main window, tray icon, registers global hotkey, and begins Qt event loop."""
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

        self.tray.show()
        self.hotkey_mgr.start()

        # Trigger welcome notification in system tray
        QTimer.singleShot(600, self.tray.show_welcome_notification)

        print(f"[WinLens] Running! Global Hotkey: {HOTKEY_DISPLAY} ({DEFAULT_HOTKEY})")
        print("[WinLens] Main Dashboard is visible on your screen.")
        return self.app.exec()


def main():
    app = WinLensApp()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
