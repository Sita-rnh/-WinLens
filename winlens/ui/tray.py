"""
Windows System Tray integration for WinLens.
"""

from typing import Callable, Optional
import webbrowser
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QMessageBox
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QPen, QBrush

from ..config import THEME, DEFAULT_HOTKEY, HOTKEY_DISPLAY, ICON_ICO_PATH, ICON_PNG_PATH


def render_icon_pixmap(size: int = 32) -> QPixmap:
    """Renders a crisp Windows 11 Fluent style icon pixmap at exact target size."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    margin = 1
    r = size - (margin * 2)
    radius = max(2, size // 5)
    painter.setBrush(QBrush(QColor(THEME["accent"])))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(margin, margin, r, r, radius, radius)

    pen_width = max(1, size // 14)
    pen = QPen(QColor("#FFFFFF"), pen_width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    cx, cy = size // 2, size // 2
    lens_r = max(3, size // 4)
    painter.drawEllipse(cx - lens_r, cy - lens_r, lens_r * 2, lens_r * 2)

    painter.setBrush(QBrush(QColor("#FFFFFF")))
    dot_r = max(1, size // 10)
    painter.drawEllipse(cx - dot_r, cy - dot_r, dot_r * 2, dot_r * 2)

    painter.end()
    return pixmap


def get_app_icon() -> QIcon:
    """Returns high-resolution multi-size icon for Windows Shell and System Tray."""
    if ICON_ICO_PATH.exists():
        icon = QIcon(str(ICON_ICO_PATH))
        if not icon.isNull():
            return icon

    if ICON_PNG_PATH.exists():
        icon = QIcon(str(ICON_PNG_PATH))
        if not icon.isNull():
            return icon

    icon = QIcon()
    for s in (16, 20, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(render_icon_pixmap(s))
    return icon


class WinLensTray(QSystemTrayIcon):
    def __init__(
        self,
        on_snip_trigger: Callable,
        on_open_dashboard: Optional[Callable] = None,
        on_exit: Optional[Callable] = None,
        parent=None,
    ):
        super().__init__(get_app_icon(), parent)
        self.setToolTip(f"WinLens - Screen Snipping & Google Lens ({HOTKEY_DISPLAY})")

        self.on_snip_trigger = on_snip_trigger
        self.on_open_dashboard = on_open_dashboard
        self.on_exit = on_exit

        self._build_context_menu()
        self.activated.connect(self._on_tray_activated)

    def _build_context_menu(self):
        menu = QMenu()
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {THEME['surface']};
                color: {THEME['text_primary']};
                border: 1px solid {THEME['surface_border']};
                border-radius: 8px;
                padding: 6px;
                font-family: 'Segoe UI Variable Text', Segoe UI, sans-serif;
                font-size: 13px;
            }}
            QMenu::item {{
                padding: 6px 24px 6px 12px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {THEME['accent']};
                color: #FFFFFF;
            }}
            QMenu::separator {{
                height: 1px;
                background: {THEME['surface_border']};
                margin: 4px 8px;
            }}
        """)

        if self.on_open_dashboard:
            action_open = menu.addAction("🪟 Open WinLens Dashboard")
            action_open.triggered.connect(self.on_open_dashboard)
            menu.addSeparator()

        action_snip = menu.addAction(f"📸 Capture Screen ({HOTKEY_DISPLAY})")
        action_snip.triggered.connect(self.on_snip_trigger)

        menu.addSeparator()

        action_lens_web = menu.addAction("🌐 Open Google Lens")
        action_lens_web.triggered.connect(lambda: webbrowser.open("https://lens.google.com/"))

        action_about = menu.addAction("ℹ️ About WinLens")
        action_about.triggered.connect(self._show_about_dialog)

        if self.on_exit:
            menu.addSeparator()
            action_exit = menu.addAction("❌ Exit")
            action_exit.triggered.connect(self.on_exit)

        self.setContextMenu(menu)

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            if self.on_open_dashboard:
                self.on_open_dashboard()
            else:
                self.on_snip_trigger()
        elif reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.on_snip_trigger()

    def show_welcome_notification(self):
        """Dispatches native Windows balloon notification to make tray icon prominently visible."""
        try:
            self.showMessage(
                "WinLens Active",
                f"Press {HOTKEY_DISPLAY} anywhere to capture screen.",
                QSystemTrayIcon.MessageIcon.Information,
                3500,
            )
        except Exception:
            pass

    def _show_about_dialog(self):
        msg = QMessageBox()
        msg.setWindowTitle("About WinLens")
        msg.setText(
            f"<b>WinLens</b> v1.0.0<br><br>"
            f"Modern Windows 11 Screen Snipping & Google Lens/Search Utility.<br><br>"
            f"• <b>Global Hotkey:</b> {HOTKEY_DISPLAY}<br>"
            f"• <b>Features:</b> Native Windows 11 OCR, Direct Google Lens Upload, Google Translate, Text Search, and Clipboard Copy."
        )
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowIcon(get_app_icon())
        msg.exec()
