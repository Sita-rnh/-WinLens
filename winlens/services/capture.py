"""
Multi-monitor Screen Capture Service for WinLens.
Captures desktop across single or multiple monitors with High-DPI support.
"""

from typing import Tuple, Optional
from PIL import Image
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPixmap, QImage, QPainter, QGuiApplication
from PyQt6.QtCore import QRect


class ScreenCaptureService:
    @staticmethod
    def get_virtual_geometry() -> dict:
        """Returns virtual screen bounding box covering all connected monitors."""
        app = QApplication.instance()
        if not app:
            screens = QGuiApplication.screens()
        else:
            screens = app.screens()

        if not screens:
            return {"left": 0, "top": 0, "width": 1920, "height": 1080}

        bounding_rect = QRect()
        for s in screens:
            bounding_rect = bounding_rect.united(s.geometry())

        return {
            "left": bounding_rect.x(),
            "top": bounding_rect.y(),
            "width": bounding_rect.width(),
            "height": bounding_rect.height(),
        }

    @staticmethod
    def capture_full_desktop() -> Tuple[Image.Image, dict]:
        """
        Captures the entire virtual desktop across all screens using Qt multi-screen compositing.
        Returns:
            Tuple of (PIL.Image, virtual_geometry_dict)
        """
        app = QApplication.instance()
        screens = app.screens() if app else QGuiApplication.screens()

        if not screens:
            raise RuntimeError("No display screens available to capture.")

        bounding_rect = QRect()
        for s in screens:
            bounding_rect = bounding_rect.united(s.geometry())

        geom = {
            "left": bounding_rect.x(),
            "top": bounding_rect.y(),
            "width": bounding_rect.width(),
            "height": bounding_rect.height(),
        }

        # Composite all screens onto a single virtual canvas
        virtual_pixmap = QPixmap(bounding_rect.width(), bounding_rect.height())
        virtual_pixmap.fill()
        painter = QPainter(virtual_pixmap)

        for s in screens:
            s_pix = s.grabWindow(0)
            geo = s.geometry()
            painter.drawPixmap(
                geo.x() - bounding_rect.x(),
                geo.y() - bounding_rect.y(),
                s_pix
            )
        painter.end()

        # Convert composite QPixmap to PIL Image
        pil_img = ScreenCaptureService.qpixmap_to_pil(virtual_pixmap)
        return pil_img, geom

    @staticmethod
    def crop_region(full_image: Image.Image, geom: dict, crop_rect: Tuple[int, int, int, int]) -> Image.Image:
        """
        Crops a specified region from the full desktop image.
        crop_rect: (x, y, width, height) in screen coordinates.
        geom: virtual geometry with 'left' and 'top' offsets.
        """
        x, y, w, h = crop_rect
        if w <= 0 or h <= 0:
            raise ValueError(f"Invalid crop dimensions: w={w}, h={h}")

        # Offset screen coordinates by virtual desktop origin
        left = x - geom.get("left", 0)
        top = y - geom.get("top", 0)
        right = left + w
        bottom = top + h

        # Clamp to image boundaries
        img_w, img_h = full_image.size
        left = max(0, min(img_w, left))
        top = max(0, min(img_h, top))
        right = max(0, min(img_w, right))
        bottom = max(0, min(img_h, bottom))

        return full_image.crop((left, top, right, bottom))

    @staticmethod
    def qpixmap_to_pil(pixmap: QPixmap) -> Image.Image:
        """Converts a QPixmap to a PIL Image (RGB)."""
        qim = pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888)
        ptr = qim.bits()
        ptr.setsize(qim.sizeInBytes())
        raw = bytes(ptr)
        pil_img = Image.frombuffer("RGBA", (qim.width(), qim.height()), raw, "raw", "RGBA", 0, 1)
        return pil_img.convert("RGB")

    @staticmethod
    def pil_to_qpixmap(pil_img: Image.Image) -> QPixmap:
        """Converts a PIL Image to PyQt6 QPixmap."""
        rgb_img = pil_img.convert("RGBA")
        data = rgb_img.tobytes("raw", "RGBA")
        qim = QImage(data, rgb_img.width, rgb_img.height, QImage.Format.Format_RGBA8888)
        return QPixmap.fromImage(qim)


_capture_service = ScreenCaptureService()


def capture_desktop() -> Tuple[Image.Image, dict]:
    return _capture_service.capture_full_desktop()


def crop_desktop_region(full_image: Image.Image, geom: dict, crop_rect: Tuple[int, int, int, int]) -> Image.Image:
    return _capture_service.crop_region(full_image, geom, crop_rect)


def pil_to_qpixmap(pil_img: Image.Image) -> QPixmap:
    return ScreenCaptureService.pil_to_qpixmap(pil_img)


def qpixmap_to_pil(pixmap: QPixmap) -> Image.Image:
    return ScreenCaptureService.qpixmap_to_pil(pixmap)
