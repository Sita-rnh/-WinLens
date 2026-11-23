"""
Windows 11 Fluent Style Floating Toolbar for WinLens.
Pops up underneath or adjacent to the user's cropped area.
"""

from typing import Callable, Optional
from PyQt6.QtCore import Qt, pyqtSignal, QPoint
from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QGraphicsDropShadowEffect,
)
from PyQt6.QtGui import QColor, QFont, QCursor

from ..config import THEME


class FluentButton(QPushButton):
    """Custom styled button following Windows 11 Fluent Design principles."""

    def __init__(self, text: str, icon_symbol: str = "", is_accent: bool = False, parent=None):
        label_text = f"{icon_symbol} {text}" if icon_symbol else text
        super().__init__(label_text, parent)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFont(QFont("Segoe UI Variable Text", 9, QFont.Weight.Medium))
        self.setFixedHeight(34)

        if is_accent:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {THEME['accent']};
                    color: #FFFFFF;
                    border: none;
                    border-radius: 6px;
                    padding: 0 12px;
                }}
                QPushButton:hover {{
                    background-color: {THEME['accent_hover']};
                }}
                QPushButton:pressed {{
                    background-color: {THEME['accent_pressed']};
                }}
                QPushButton:disabled {{
                    background-color: #555555;
                    color: #888888;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {THEME['surface']};
                    color: {THEME['text_primary']};
                    border: 1px solid {THEME['surface_border']};
                    border-radius: 6px;
                    padding: 0 12px;
                }}
                QPushButton:hover {{
                    background-color: {THEME['surface_hover']};
                    border-color: {THEME['accent']};
                }}
                QPushButton:pressed {{
                    background-color: {THEME['accent']};
                    color: #FFFFFF;
                }}
                QPushButton:disabled {{
                    background-color: #262626;
                    color: #666666;
                    border-color: #333333;
                }}
            """)


class FloatingToolbar(QWidget):
    """
    Floating toolbar containing actions:
    [ Copy Text ], [ Translate ], [ Search with Google ], [ Google Lens ], [ Save ], [ Cancel ]
    """

    copy_text_requested = pyqtSignal()
    translate_requested = pyqtSignal()
    search_google_requested = pyqtSignal()
    google_lens_requested = pyqtSignal()
    save_image_requested = pyqtSignal()
    cancel_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(
            Qt.WindowType.SubWindow
            | Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self._build_ui()

    def _build_ui(self):
        # Outer container frame for drop shadow and acrylic rounded card look
        self.container = QFrame(self)
        self.container.setObjectName("container")
        self.container.setStyleSheet(f"""
            QFrame#container {{
                background-color: {THEME['bg_acrylic']};
                border: 1px solid {THEME['surface_border']};
                border-radius: 9px;
            }}
        """)

        # Drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 4)
        self.container.setGraphicsEffect(shadow)

        # Toolbar Layout
        layout = QHBoxLayout(self.container)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(6)

        # App Mini Brand / Indicator
        brand_label = QLabel("WinLens", self.container)
        brand_label.setFont(QFont("Segoe UI Variable Display", 9, QFont.Weight.Bold))
        brand_label.setStyleSheet(f"color: {THEME['accent']}; padding-right: 4px;")
        layout.addWidget(brand_label)

        # Separator line
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #404040; max-height: 20px;")
        layout.addWidget(sep)

        # Action Buttons
        self.btn_copy = FluentButton("Copy Text", "📋", is_accent=True, parent=self.container)
        self.btn_copy.setToolTip("Extract and copy text via OCR to Windows Clipboard")
        self.btn_copy.clicked.connect(self.copy_text_requested.emit)
        layout.addWidget(self.btn_copy)

        self.btn_translate = FluentButton("Translate", "🌐", is_accent=False, parent=self.container)
        self.btn_translate.setToolTip("Translate extracted text in Google Translate")
        self.btn_translate.clicked.connect(self.translate_requested.emit)
        layout.addWidget(self.btn_translate)

        self.btn_search = FluentButton("Search with Google", "🔍", is_accent=False, parent=self.container)
        self.btn_search.setToolTip("Search recognized text or image on Google")
        self.btn_search.clicked.connect(self.search_google_requested.emit)
        layout.addWidget(self.btn_search)

        self.btn_lens = FluentButton("Google Lens", "📷", is_accent=False, parent=self.container)
        self.btn_lens.setToolTip("Directly reverse search cropped region with Google Lens")
        self.btn_lens.clicked.connect(self.google_lens_requested.emit)
        layout.addWidget(self.btn_lens)

        # Separator line
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet("color: #404040; max-height: 20px;")
        layout.addWidget(sep2)

        self.btn_save = FluentButton("Save", "💾", is_accent=False, parent=self.container)
        self.btn_save.setToolTip("Save snip as image file")
        self.btn_save.clicked.connect(self.save_image_requested.emit)
        layout.addWidget(self.btn_save)

        self.btn_cancel = FluentButton("", "✕", is_accent=False, parent=self.container)
        self.btn_cancel.setToolTip("Cancel snipping (Esc)")
        self.btn_cancel.setFixedWidth(34)
        self.btn_cancel.clicked.connect(self.cancel_requested.emit)
        layout.addWidget(self.btn_cancel)

        # Wrap in main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addWidget(self.container)

        self.adjustSize()

    def set_busy(self, busy: bool, message: str = ""):
        """Disables/enables buttons during OCR or network uploads."""
        self.btn_copy.setEnabled(not busy)
        self.btn_translate.setEnabled(not busy)
        self.btn_search.setEnabled(not busy)
        self.btn_lens.setEnabled(not busy)
        self.btn_save.setEnabled(not busy)
        if busy and message:
            self.btn_copy.setText(f"⏳ {message}")
        else:
            self.btn_copy.setText("📋 Copy Text")

