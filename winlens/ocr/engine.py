"""
OCR Engine implementation for WinLens.
Primary: Windows 11 Native OCR (via Windows.Media.Ocr in PowerShell 5.1).
Fallback: pytesseract (if installed and configured).
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Union, Optional
from PIL import Image

from ..config import OCR_SCRIPT_PATH


class OCREngine:
    def __init__(self, script_path: Optional[Path] = None):
        self.script_path = script_path or OCR_SCRIPT_PATH

    def recognize_from_file(self, image_path: Union[str, Path]) -> str:
        """Run OCR on an image file using Windows 11 Native OCR with fallback."""
        abs_path = str(Path(image_path).resolve())
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"Image not found at {abs_path}")

        # Try Windows 11 Native OCR via powershell.exe (Windows PowerShell 5.1)
        win_text = self._run_windows_native_ocr(abs_path)
        if win_text is not None and win_text.strip():
            return win_text.strip()

        # Fallback to pytesseract if available
        tess_text = self._run_pytesseract_ocr(abs_path)
        if tess_text is not None and tess_text.strip():
            return tess_text.strip()

        return win_text.strip() if win_text else ""

    def recognize_image(self, image: Image.Image) -> str:
        """Run OCR on a PIL Image by writing to a temporary file and cleaning up."""
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            image.save(tmp_path, format="PNG")
            return self.recognize_from_file(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    def _run_windows_native_ocr(self, image_path: str) -> Optional[str]:
        """Invoke Windows 11 Native Media OCR via powershell.exe."""
        if not self.script_path.exists():
            return None

        cmd = [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(self.script_path),
            "-ImagePath",
            image_path,
        ]

        try:
            # Creation flag to hide console window completely on Windows
            creationflags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                creationflags=creationflags,
                timeout=15,
            )
            if proc.returncode == 0:
                return proc.stdout.strip()
            else:
                return None
        except Exception:
            return None

    def _run_pytesseract_ocr(self, image_path: str) -> Optional[str]:
        """Attempt OCR via pytesseract if available."""
        try:
            import pytesseract
            img = Image.open(image_path)
            return pytesseract.image_to_string(img)
        except Exception:
            return None


# Global convenience function
_default_engine = OCREngine()


def ocr_image(image_or_path: Union[Image.Image, str, Path]) -> str:
    """Convenience function to perform OCR on either a PIL Image or image file path."""
    if isinstance(image_or_path, (str, Path)):
        return _default_engine.recognize_from_file(image_or_path)
    elif isinstance(image_or_path, Image.Image):
        return _default_engine.recognize_image(image_or_path)
    else:
        raise TypeError(f"Unsupported image type: {type(image_or_path)}")

