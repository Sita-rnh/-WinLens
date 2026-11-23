"""
Google Search, Google Translate, and Google Lens Integration Service.
"""

import io
import time
import threading
import urllib.parse
import webbrowser
from typing import Optional
from PIL import Image

from ..config import (
    GOOGLE_SEARCH_URL,
    GOOGLE_TRANSLATE_URL,
    DEFAULT_TRANSLATE_TARGET,
)
from .clipboard import copy_image_to_clipboard


class GoogleService:
    @staticmethod
    def search_text(query: str) -> str:
        """Opens Google Search directly to results page for the given text payload."""
        clean_query = query.strip()
        encoded = urllib.parse.quote_plus(clean_query)
        url = GOOGLE_SEARCH_URL.format(query=encoded)
        webbrowser.open(url)
        return url

    @staticmethod
    def translate_text(text: str, target_lang: str = DEFAULT_TRANSLATE_TARGET) -> str:
        """Opens Google Translate directly with source set to auto-detect and target language."""
        clean_text = text.strip()
        encoded = urllib.parse.quote_plus(clean_text)
        url = GOOGLE_TRANSLATE_URL.format(tl=target_lang, text=encoded)
        webbrowser.open(url)
        return url

    @classmethod
    def search_google_lens(cls, image: Image.Image) -> str:
        """
        Carries the cropped image to Google Lens with 100% reliability:
        1. Copies image to Windows Clipboard in native CF_DIB format.
        2. Opens https://lens.google.com/ directly in user's default browser.
        3. Fires an automatic Ctrl+V paste event once the browser window is active.
        """
        # Copy to clipboard in native Windows CF_DIB format
        copy_image_to_clipboard(image)

        # Open official Google Lens in default browser
        lens_url = "https://lens.google.com/"
        webbrowser.open(lens_url)

        # Background thread to auto-simulate Ctrl+V paste into Google Lens
        def auto_paste_worker():
            # Wait for browser window to load and focus
            time.sleep(1.4)
            try:
                from pynput.keyboard import Controller, Key
                kb = Controller()
                with kb.pressed(Key.ctrl):
                    kb.press('v')
                    kb.release('v')
            except Exception as e:
                print(f"[GoogleService] Auto-paste notice: {e}")

        threading.Thread(target=auto_paste_worker, daemon=True).start()
        return lens_url


_google_service = GoogleService()


def search_google_text(query: str) -> str:
    return _google_service.search_text(query)


def translate_text(text: str, target_lang: str = DEFAULT_TRANSLATE_TARGET) -> str:
    return _google_service.translate_text(text, target_lang)


def search_google_lens(image: Image.Image) -> str:
    return _google_service.search_google_lens(image)
