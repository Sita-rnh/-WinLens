"""
Snipping Overlay Widget for WinLens.
Captures screen, provides rubberband selection, dark translucent mask,
and anchors the FloatingToolbar with asynchronous OCR & Google actions.
"""

from typing import Optional, Tuple
from PIL import Image

from PyQt6.QtCore import (
    Qt,
    QRect,
    QRectF,
    QPoint,
    pyqtSignal,
    QThreadPool,
    QRunnable,
    QObject,
)
from PyQt6.QtWidgets import QWidget, QFileDialog
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QPen,
    QBrush,
    QPainterPath,
    QFont,
    QCursor,
    QPixmap,
)

from ..config import THEME
from ..ocr.engine import ocr_image
from ..services.capture import capture_desktop, crop_desktop_region, pil_to_qpixmap
from ..services.google import search_google_text, translate_text, search_google_lens
from ..services.clipboard import copy_text_to_clipboard, save_image_to_disk
from .toolbar import FloatingToolbar
from .toast import ToastNotification


class WorkerSignals(QObject):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)


class ActionWorker(QRunnable):
    """Executes long-running OCR or Network tasks in a background thread."""

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self):
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.signals.finished.emit(result)
        except Exception as e:
            self.signals.error.emit(str(e))


class SnippingOverlay(QWidget):
    closed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setCursor(QCursor(Qt.CursorShape.CrossCursor))
        self.setMouseTracking(True)

        self.thread_pool = QThreadPool.globalInstance()

        # Selection state
        self.origin = QPoint()
        self.current_pos = QPoint()
        self.crop_rect = QRect()
        self.is_selecting = False
        self.selection_done = False

        # Captured screen data
        self.full_desktop_img: Optional[Image.Image] = None
        self.geom: dict = {}
        self.background_pixmap: Optional[QPixmap] = None

        # Floating Toolbar child
        self.toolbar = FloatingToolbar(self)
        self.toolbar.hide()
        self._wire_toolbar()

    def _wire_toolbar(self):
        self.toolbar.copy_text_requested.connect(self._on_copy_text)
        self.toolbar.translate_requested.connect(self._on_translate)
        self.toolbar.search_google_requested.connect(self._on_search_google)
        self.toolbar.google_lens_requested.connect(self._on_google_lens)
        self.toolbar.save_image_requested.connect(self._on_save_image)
        self.toolbar.cancel_requested.connect(self.close_overlay)

    def start_snipping(self):
        """Captures desktop and presents overlay across all screens."""
        # 1. Grab desktop image and geometry
        self.full_desktop_img, self.geom = capture_desktop()
        self.background_pixmap = pil_to_qpixmap(self.full_desktop_img)

        # 2. Position overlay across virtual screen coordinates
        vx = self.geom.get("left", 0)
        vy = self.geom.get("top", 0)
        vw = self.geom.get("width", 1920)
        vh = self.geom.get("height", 1080)
        self.setGeometry(vx, vy, vw, vh)

        # 3. Reset selection state
        self.origin = QPoint()
        self.current_pos = QPoint()
        self.crop_rect = QRect()
        self.is_selecting = False
        self.selection_done = False
        self.toolbar.hide()

        # 4. Show fullscreen
        self.show()
        self.activateWindow()

    def close_overlay(self):
        """Cleanly dismisses overlay."""
        self.toolbar.hide()
        self.hide()
        self.closed.emit()

    def _get_cropped_pil_image(self) -> Optional[Image.Image]:
        """Crops selected region from full desktop PIL Image."""
        if self.crop_rect.isNull() or self.crop_rect.width() <= 0 or self.crop_rect.height() <= 0:
            return None
        rect_tuple = (
            self.crop_rect.x(),
            self.crop_rect.y(),
            self.crop_rect.width(),
            self.crop_rect.height(),
        )
        return crop_desktop_region(self.full_desktop_img, self.geom, rect_tuple)

    # ----------------- Toolbar Action Handlers -----------------

    def _on_copy_text(self):
        img = self._get_cropped_pil_image()
        if img is None:
            return

        self.toolbar.set_busy(True, "Reading Text...")

        def task():
            return ocr_image(img)

        worker = ActionWorker(task)

        def on_done(text: str):
            self.toolbar.set_busy(False)
            if text:
                copy_text_to_clipboard(text)
                preview = text if len(text) <= 40 else text[:37] + "..."
                ToastNotification.show_message(f"✓ Copied: \"{preview}\"")
            else:
                ToastNotification.show_message("⚠️ No text detected in selection.")
            self.close_overlay()

        def on_error(err: str):
            self.toolbar.set_busy(False)
            ToastNotification.show_message(f"❌ OCR Error: {err}")
            self.close_overlay()

        worker.signals.finished.connect(on_done)
        worker.signals.error.connect(on_error)
        self.thread_pool.start(worker)

    def _on_translate(self):
        img = self._get_cropped_pil_image()
        if img is None:
            return

        self.toolbar.set_busy(True, "Translating...")

        def task():
            return ocr_image(img)

        worker = ActionWorker(task)

        def on_done(text: str):
            self.toolbar.set_busy(False)
            if text:
                translate_text(text)
                ToastNotification.show_message("🌐 Opening Google Translate...")
            else:
                # If no text found, launch Google Lens translate fallback
                search_google_lens(img)
                ToastNotification.show_message("🌐 No text detected: Opening Google Lens...")
            self.close_overlay()

        def on_error(err: str):
            self.toolbar.set_busy(False)
            ToastNotification.show_message(f"❌ Error: {err}")
            self.close_overlay()

        worker.signals.finished.connect(on_done)
        worker.signals.error.connect(on_error)
        self.thread_pool.start(worker)

    def _on_search_google(self):
        img = self._get_cropped_pil_image()
        if img is None:
            return

        self.toolbar.set_busy(True, "Searching...")

        def task():
            text = ocr_image(img)
            return text

        worker = ActionWorker(task)

        def on_done(text: str):
            self.toolbar.set_busy(False)
            if text and len(text.strip()) > 1:
                search_google_text(text)
                preview = text if len(text) <= 35 else text[:32] + "..."
                ToastNotification.show_message(f"🔍 Searching Google: \"{preview}\"")
            else:
                search_google_lens(img)
                ToastNotification.show_message("📷 Opening Google Lens (Press Ctrl+V to paste)", duration_ms=4000)
            self.close_overlay()

        def on_error(err: str):
            self.toolbar.set_busy(False)
            ToastNotification.show_message(f"❌ Error: {err}")
            self.close_overlay()

        worker.signals.finished.connect(on_done)
        worker.signals.error.connect(on_error)
        self.thread_pool.start(worker)

    def _on_google_lens(self):
        img = self._get_cropped_pil_image()
        if img is None:
            return

        self.toolbar.set_busy(True, "Opening Lens...")
        ToastNotification.show_message("📷 Opening Google Lens (Auto-pasting image)...", duration_ms=4000)

        def task():
            return search_google_lens(img)

        worker = ActionWorker(task)

        def on_done(url: str):
            self.toolbar.set_busy(False)
            self.close_overlay()

        def on_error(err: str):
            self.toolbar.set_busy(False)
            ToastNotification.show_message(f"❌ Lens error: {err}")
            self.close_overlay()

        worker.signals.finished.connect(on_done)
        worker.signals.error.connect(on_error)
        self.thread_pool.start(worker)

    def _on_save_image(self):
        img = self._get_cropped_pil_image()
        if img is None:
            return

        # Hide overlay temporarily to show native file dialog
        self.hide()
        filepath, _ = QFileDialog.getSaveFileName(
            None,
            "Save Screen Snip",
            "WinLens_Snip.png",
            "PNG Image (*.png);;JPEG Image (*.jpg *.jpeg);;All Files (*.*)"
        )
        if filepath:
            if save_image_to_disk(img, filepath):
                ToastNotification.show_message("💾 Snip saved successfully!")
            else:
                ToastNotification.show_message("❌ Failed to save image.")
        self.close_overlay()

    # ----------------- Mouse & Paint Events -----------------

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # If clicking outside toolbar, begin new selection
            if self.toolbar.isVisible() and self.toolbar.geometry().contains(event.position().toPoint()):
                return
            self.toolbar.hide()
            self.origin = event.position().toPoint()
            self.current_pos = self.origin
            self.crop_rect = QRect()
            self.is_selecting = True
            self.selection_done = False
            self.update()

    def mouseMoveEvent(self, event):
        if self.is_selecting:
            self.current_pos = event.position().toPoint()
            self.crop_rect = QRect(self.origin, self.current_pos).normalized()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.is_selecting:
            self.is_selecting = False
            self.current_pos = event.position().toPoint()
            self.crop_rect = QRect(self.origin, self.current_pos).normalized()

            if self.crop_rect.width() > 15 and self.crop_rect.height() > 15:
                self.selection_done = True
                self._position_floating_toolbar()
                self.toolbar.show()
            else:
                self.crop_rect = QRect()
                self.toolbar.hide()
            self.update()

    def _position_floating_toolbar(self):
        """Intelligently position toolbar underneath or above the crop box within viewport bounds."""
        tb_size = self.toolbar.sizeHint()
        tb_w = tb_size.width()
        tb_h = tb_size.height()

        # Center horizontally under the selection
        x = self.crop_rect.x() + (self.crop_rect.width() - tb_w) // 2
        y = self.crop_rect.bottom() + 10

        # Boundary checks
        vw = self.width()
        vh = self.height()

        # If goes past bottom edge, place above the crop rect
        if y + tb_h > vh - 20:
            y = self.crop_rect.top() - tb_h - 10

        # Clamp horizontal inside screen
        if x < 15:
            x = 15
        elif x + tb_w > vw - 15:
            x = vw - tb_w - 15

        # If still off top
        if y < 15:
            y = self.crop_rect.top() + 10

        self.toolbar.move(x, y)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close_overlay()
        else:
            super().keyPressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Paint underlying captured desktop image
        if self.background_pixmap is not None:
            painter.drawPixmap(0, 0, self.background_pixmap)

        # 2. Paint dimmed translucent mask everywhere outside crop_rect
        mask_path = QPainterPath()
        mask_path.addRect(QRectF(self.rect()))

        if not self.crop_rect.isNull() and self.crop_rect.isValid():
            crop_path = QPainterPath()
            crop_path.addRect(QRectF(self.crop_rect))
            mask_path = mask_path.subtracted(crop_path)

        # Dark translucent mask (45% opacity)
        painter.fillPath(mask_path, QColor(0, 0, 0, 115))

        # 3. Paint border and badge for active selection
        if not self.crop_rect.isNull() and self.crop_rect.isValid():
            # Border
            pen = QPen(QColor(THEME["accent"]), 2)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(self.crop_rect)

            # Corner handles
            handle_size = 6
            half = handle_size // 2
            handles = [
                self.crop_rect.topLeft(),
                self.crop_rect.topRight(),
                self.crop_rect.bottomLeft(),
                self.crop_rect.bottomRight(),
            ]
            painter.setBrush(QBrush(QColor(THEME["accent"])))
            painter.setPen(Qt.PenStyle.NoPen)
            for pt in handles:
                painter.drawRect(pt.x() - half, pt.y() - half, handle_size, handle_size)

            # Dimension badge (e.g. "450 × 280 px")
            w_text = f"{self.crop_rect.width()} × {self.crop_rect.height()} px"
            font = QFont("Segoe UI", 8, QFont.Weight.Medium)
            painter.setFont(font)

            badge_w = 90
            badge_h = 22
            badge_x = self.crop_rect.x()
            badge_y = self.crop_rect.y() - badge_h - 6
            if badge_y < 10:
                badge_y = self.crop_rect.y() + 6

            badge_rect = QRectF(badge_x, badge_y, badge_w, badge_h)
            painter.setBrush(QBrush(QColor(30, 30, 30, 220)))
            painter.setPen(QPen(QColor(THEME["accent"]), 1))
            painter.drawRoundedRect(badge_rect, 4, 4)

            painter.setPen(QPen(QColor("#FFFFFF")))
            painter.drawText(badge_rect, Qt.AlignmentFlag.AlignCenter, w_text)

