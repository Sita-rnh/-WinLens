"""
Main Dashboard Window for WinLens.
Provides an elegant, visible Windows 11 Fluent UI interface
with a prominent 'New Snip' button, feature highlights, and hotkey info.
"""

from typing import Callable, Optional
import webbrowser
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QPushButton,
    QLabel,
    QFrame,
    QGraphicsDropShadowEffect,
    QCheckBox,
)
from PyQt6.QtGui import QFont, QColor, QCursor, QIcon

from ..config import THEME, HOTKEY_DISPLAY
from .tray import get_app_icon


class FeatureCard(QFrame):
    """Card explaining a core feature of WinLens."""

    def __init__(self, icon: str, title: str, description: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {THEME['surface']};
                border: 1px solid {THEME['surface_border']};
                border-radius: 8px;
                padding: 10px;
            }}
            QFrame:hover {{
                border-color: {THEME['accent']};
                background-color: {THEME['surface_hover']};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        icon_label = QLabel(icon, self)
        icon_label.setFont(QFont("Segoe UI Emoji", 14))
        icon_label.setStyleSheet("border: none; background: transparent;")
        header_layout.addWidget(icon_label)

        title_label = QLabel(title, self)
        title_label.setFont(QFont("Segoe UI Variable Display", 10, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {THEME['text_primary']}; border: none; background: transparent;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        desc_label = QLabel(description, self)
        desc_label.setFont(QFont("Segoe UI Variable Text", 9))
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet(f"color: {THEME['text_secondary']}; border: none; background: transparent;")
        layout.addWidget(desc_label)


class MainWindow(QMainWindow):
    snip_requested = pyqtSignal()

    def __init__(self, on_snip: Callable, on_exit: Optional[Callable] = None, parent=None):
        super().__init__(parent)
        self.on_snip = on_snip
        self.on_exit = on_exit

        self.setWindowTitle("WinLens - Screen Snipping & Google Lens Utility")
        self.setWindowIcon(get_app_icon())
        self.resize(580, 480)
        self.setMinimumSize(520, 420)

        # Apply dark theme styling
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {THEME['bg_acrylic']};
            }}
            QLabel {{
                color: {THEME['text_primary']};
            }}
        """)

        self._build_ui()

    def _build_ui(self):
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(28, 24, 28, 20)
        main_layout.setSpacing(18)

        # Header Section
        header_layout = QHBoxLayout()
        header_layout.setSpacing(14)

        # Icon badge
        icon_label = QLabel(self)
        icon_pixmap = get_app_icon().pixmap(QSize(44, 44))
        icon_label.setPixmap(icon_pixmap)
        header_layout.addWidget(icon_label)

        title_vbox = QVBoxLayout()
        title_vbox.setSpacing(2)

        app_title = QLabel("WinLens", self)
        app_title.setFont(QFont("Segoe UI Variable Display", 18, QFont.Weight.Bold))
        title_vbox.addWidget(app_title)

        app_sub = QLabel("Screen Snipping & Instant Google Lens / Translate Utility", self)
        app_sub.setFont(QFont("Segoe UI Variable Text", 10))
        app_sub.setStyleSheet(f"color: {THEME['text_secondary']};")
        title_vbox.addWidget(app_sub)

        header_layout.addLayout(title_vbox)
        header_layout.addStretch()

        main_layout.addLayout(header_layout)

        # Hero Action Card: Prominent Snip Button
        hero_card = QFrame(self)
        hero_card.setStyleSheet(f"""
            QFrame {{
                background-color: {THEME['surface']};
                border: 1px solid {THEME['accent']};
                border-radius: 10px;
                padding: 14px;
            }}
        """)
        hero_layout = QHBoxLayout(hero_card)
        hero_layout.setContentsMargins(16, 12, 16, 12)
        hero_layout.setSpacing(16)

        btn_snip = QPushButton(f"📸  New Snip ({HOTKEY_DISPLAY})", hero_card)
        btn_snip.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_snip.setFont(QFont("Segoe UI Variable Display", 11, QFont.Weight.Bold))
        btn_snip.setFixedHeight(44)
        btn_snip.setStyleSheet(f"""
            QPushButton {{
                background-color: {THEME['accent']};
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                padding: 0 24px;
            }}
            QPushButton:hover {{
                background-color: {THEME['accent_hover']};
            }}
            QPushButton:pressed {{
                background-color: {THEME['accent_pressed']};
            }}
        """)
        btn_snip.clicked.connect(self._trigger_snip)
        hero_layout.addWidget(btn_snip)

        hero_info = QLabel(f"Global Hotkey: <b>{HOTKEY_DISPLAY}</b><br><span style='color:{THEME['text_secondary']};'>Press anytime, anywhere on Windows</span>", hero_card)
        hero_info.setFont(QFont("Segoe UI Variable Text", 9))
        hero_layout.addWidget(hero_info)
        hero_layout.addStretch()

        main_layout.addWidget(hero_card)

        # Section Title: Core Capabilities
        sec_label = QLabel("Toolbar Actions Available on Every Snip:", self)
        sec_label.setFont(QFont("Segoe UI Variable Display", 10, QFont.Weight.DemiBold))
        main_layout.addWidget(sec_label)

        # 2x2 Feature Grid
        grid = QGridLayout()
        grid.setSpacing(12)

        card1 = FeatureCard(
            "📋",
            "Copy Text (OCR)",
            "Native Windows 11 OCR extracts text with sub-second speed directly to your clipboard."
        )
        card2 = FeatureCard(
            "🌐",
            "Translate",
            "Sends recognized text directly to Google Translate with automatic language detection."
        )
        card3 = FeatureCard(
            "🔍",
            "Search with Google",
            "Instant web search with extracted text or visual search payload in your default browser."
        )
        card4 = FeatureCard(
            "📷",
            "Google Lens",
            "Direct multipart upload to Google Lens for visual matching and web analysis."
        )

        grid.addWidget(card1, 0, 0)
        grid.addWidget(card2, 0, 1)
        grid.addWidget(card3, 1, 0)
        grid.addWidget(card4, 1, 1)

        main_layout.addLayout(grid)

        # Footer Status & Quick Links
        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(0, 8, 0, 0)

        self.chk_tray = QCheckBox("Minimize to system tray when closed", self)
        self.chk_tray.setChecked(True)
        self.chk_tray.setStyleSheet(f"""
            QCheckBox {{
                color: {THEME['text_secondary']};
                font-size: 11px;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border-radius: 3px;
                border: 1px solid {THEME['surface_border']};
                background: {THEME['surface']};
            }}
            QCheckBox::indicator:checked {{
                background-color: {THEME['accent']};
                border-color: {THEME['accent']};
            }}
        """)
        footer_layout.addWidget(self.chk_tray)
        footer_layout.addStretch()

        btn_about = QPushButton("About", self)
        btn_about.setFont(QFont("Segoe UI Variable Text", 9))
        btn_about.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_about.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {THEME['accent']};
                border: none;
                padding: 4px 8px;
            }}
            QPushButton:hover {{
                text-decoration: underline;
            }}
        """)
        btn_about.clicked.connect(self._show_about)
        footer_layout.addWidget(btn_about)

        main_layout.addLayout(footer_layout)

    def _trigger_snip(self):
        """Minimizes the window temporarily and triggers screen snipping."""
        self.hide()
        self.on_snip()

    def _show_about(self):
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            "About WinLens",
            f"<b>WinLens Utility</b> v1.0.0<br><br>"
            f"Windows 11 Screen Snipping & Google Lens Integration.<br><br>"
            f"• <b>Shortcut:</b> {HOTKEY_DISPLAY}<br>"
            f"• <b>OCR Engine:</b> Windows.Media.Ocr.OcrEngine (Native Win11)<br>"
            f"• <b>Web Integrations:</b> Google Lens, Translate, Search"
        )

    def closeEvent(self, event):
        """Handles close event according to minimize-to-tray preference."""
        if self.chk_tray.isChecked():
            event.ignore()
            self.hide()
        else:
            if self.on_exit:
                self.on_exit()
            else:
                event.accept()

