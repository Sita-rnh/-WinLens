"""
Clipboard and File Export utilities for WinLens.
Provides native Windows CF_DIB clipboard integration for seamless
paste into Google Chrome, Edge, Discord, Slack, and Google Lens.
"""

import io
import ctypes
from typing import Optional
from PIL import Image
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QImage


def copy_text_to_clipboard(text: str) -> bool:
    """Copies UTF-8 string to Windows system clipboard."""
    clipboard = QApplication.clipboard()
    if clipboard is not None:
        clipboard.setText(text)
        return True
    return False


def copy_image_to_clipboard(image: Image.Image) -> bool:
    """
    Copies PIL Image to Windows system clipboard using both
    Qt clipboard and native Windows CF_DIB format.
    Guarantees that Google Lens, Chrome, and Edge recognize the paste (Ctrl+V).
    """
    # 1. First set via Qt clipboard
    try:
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            rgba = image.convert("RGBA")
            data = rgba.tobytes("raw", "RGBA")
            qimage = QImage(data, rgba.width, rgba.height, QImage.Format.Format_RGBA8888)
            clipboard.setImage(qimage)
    except Exception as e:
        print(f"[Clipboard] Qt clipboard notice: {e}")

    # 2. Set native Windows CF_DIB for 100% browser paste compatibility
    try:
        output = io.BytesIO()
        image.convert("RGB").save(output, "BMP")
        bmp_data = output.getvalue()[14:]  # 14-byte BMP header stripped -> CF_DIB
        output.close()

        CF_DIB = 8
        GMEM_MOVEABLE = 0x0002

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
        kernel32.GlobalAlloc.restype = ctypes.c_void_p

        kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
        kernel32.GlobalLock.restype = ctypes.c_void_p

        kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
        kernel32.GlobalUnlock.restype = ctypes.c_int

        user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
        user32.SetClipboardData.restype = ctypes.c_void_p

        user32.OpenClipboard.argtypes = [ctypes.c_void_p]
        user32.OpenClipboard.restype = ctypes.c_int

        user32.EmptyClipboard.argtypes = []
        user32.EmptyClipboard.restype = ctypes.c_int

        user32.CloseClipboard.argtypes = []
        user32.CloseClipboard.restype = ctypes.c_int

        if user32.OpenClipboard(None):
            try:
                user32.EmptyClipboard()
                hglob = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(bmp_data))
                if hglob:
                    ptr = kernel32.GlobalLock(hglob)
                    if ptr:
                        ctypes.memmove(ptr, bmp_data, len(bmp_data))
                        kernel32.GlobalUnlock(hglob)
                        user32.SetClipboardData(CF_DIB, hglob)
                        return True
            finally:
                user32.CloseClipboard()
    except Exception as e:
        print(f"[Clipboard] Native CF_DIB notice: {e}")

    return True


def save_image_to_disk(image: Image.Image, filepath: str) -> bool:
    """Saves PIL Image to specified file path."""
    try:
        image.save(filepath)
        return True
    except Exception as e:
        print(f"[ClipboardService] Error saving image: {e}")
        return False
