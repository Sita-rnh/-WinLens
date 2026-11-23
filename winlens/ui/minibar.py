"""
Quick Launch Mini Bar for WinLens.
A sleek Windows 11 Fluent style floating pill widget at the top of the screen.
Allows instant one-click snipping without hunting in the system tray.
"""

from typing import Callable, Optional
from PyQt6.QtCore import Qt, QPoint, pyqtSignal
from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QGraphicsDropShadowEffect,
)
from PyQt6.QtGui import QColor, QFont, QCursor, QMouseEvent

from ..config import THEME, HOTKEY_DISPLAY
from .tray import get_app_icon


class QuickLaunchBar(QWidget):
    snip_clicked = pyqtSignal()
    hide_clicked = pyqtSignal()

    def __init__(self, on_snip: Callable, parent=None):
        super().__init__(parent)
        self.on_snip = on_snip
        self._drag_pos = QPoint()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self._build_ui()
        self._position_top_center()

    def _build_ui(self):
        container = QFrame(self)
        container.setObjectName("container")
        container.setStyleSheet(f"""
            QFrame#container {{
                background-color: {THEME['bg_acrylic']};
                border: 1px solid {THEME['surface_border']};
                border-radius: 18px;
            }}
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(16)
        shadow.setColor(QColor(0, 0, 0, 140))
        shadow.setOffset(0, 3)
        container.setGraphicsEffect(shadow)

        layout = QHBoxLayout(container)
        layout.setContentsMargins(12, 4, 8, 4)
        layout.setSpacing(8)

        # Snip Button with icon
        self.btn_snip = QPushButton(f"📸 Snip ({HOTKEY_DISPLAY})", container)
        self.btn_snip.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_snip.setFont(QFont("Segoe UI Variable Text", 9, QFont.Weight.DemiBold))
        self.btn_snip.setStyleSheet(f"""
            QPushButton {{
                background-color: {THEME['accent']};
                color: #FFFFFF;
                border: none;
                border-radius: 12px;
                padding: 4px 14px;
            }}
            QPushButton:hover {{
                background-color: {THEME['accent_hover']};
            }}
            QPushButton:pressed {{
                background-color: {THEME['accent_pressed']};
            }}
        """)
        self.btn_snip.clicked.connect(self.on_snip)
        layout.addWidget(self.btn_snip)

        # Minimize to tray button
        self.btn_close = QPushButton("✕", container)
        self.btn_close.setToolTip("Minimize to System Tray")
        self.btn_close.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_close.setFont(QFont("Segoe UI", 8))
        self.btn_close.setFixedSize(22, 22)
        self.btn_close.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {THEME['text_secondary']};
                border: none;
                border-radius: 11px;
            }}
            QPushButton:hover {{
                background-color: {THEME['surface_hover']};
                color: #FFFFFF;
            }}
        """)
        self.btn_close.clicked.connect(self.hide)
        layout.addWidget(self.btn_close)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.addWidget(container)

        self.adjustSize()

    def _position_top_center(self):
        """Positions the mini bar at the top center of the primary screen."""
        from PyQt6.QtGui import QGuiApplication
        screen = QGuiApplication.primaryScreen()
        if screen:
            geom = screen.geometry()
            x = geom.x() + (geom.width() - self.width()) // 2
            y = geom.y() + 16
            self.move(x, y)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

