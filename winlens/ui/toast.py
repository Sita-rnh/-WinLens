"""
Modern Windows 11 style Toast Notification for WinLens.
"""

from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QGraphicsOpacityEffect
from PyQt6.QtGui import QColor, QFont

from ..config import THEME


class ToastNotification(QWidget):
    _active_toast = None

    def __init__(self, message: str, duration_ms: int = 2500, parent=None):
        super().__init__(parent)
        self.duration_ms = duration_ms

        # Configure window flags for popup toast
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        # Layout & Styling
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(10)

        self.label = QLabel(message, self)
        self.label.setFont(QFont("Segoe UI Variable Text", 10, QFont.Weight.Medium))
        self.label.setStyleSheet(f"color: {THEME['text_primary']}; background: transparent;")
        layout.addWidget(self.label)

        # Style card
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {THEME['surface']};
                border: 1px solid {THEME['accent']};
                border-radius: 8px;
            }}
        """)

        self.adjustSize()

        # Fade in/out animation
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0.0)

        # Timer to start fading out
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._fade_out)

    def show_animated(self, pos: QPoint = None):
        """Show toast with smooth fade in."""
        if pos is not None:
            self.move(pos)
        self.show()

        self.fade_anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_anim.setDuration(200)
        self.fade_anim.setStartValue(0.0)
        self.fade_anim.setEndValue(1.0)
        self.fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.fade_anim.start()

        self.timer.start(self.duration_ms)

    def _fade_out(self):
        """Fade out and close."""
        self.fade_anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_anim.setDuration(250)
        self.fade_anim.setStartValue(1.0)
        self.fade_anim.setEndValue(0.0)
        self.fade_anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self.fade_anim.finished.connect(self.close)
        self.fade_anim.start()

    @classmethod
    def show_message(cls, message: str, duration_ms: int = 2500, center_x: int = None, top_y: int = None):
        """Utility to show a singleton toast at top center or specified coordinates."""
        if cls._active_toast is not None:
            try:
                cls._active_toast.close()
            except Exception:
                pass

        toast = cls(message, duration_ms)
        cls._active_toast = toast

        if center_x is not None and top_y is not None:
            x = center_x - (toast.width() // 2)
            y = top_y
        else:
            # Default to top center of primary screen
            from PyQt6.QtGui import QGuiApplication
            screen = QGuiApplication.primaryScreen()
            if screen:
                rect = screen.geometry()
                x = rect.x() + (rect.width() - toast.width()) // 2
                y = rect.y() + 40
            else:
                x, y = 100, 100

        toast.show_animated(QPoint(x, y))
        return toast

