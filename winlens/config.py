"""
WinLens Configuration
"""

from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
OCR_SCRIPT_PATH = BASE_DIR / "ocr" / "win_ocr.ps1"
ASSETS_DIR = BASE_DIR / "assets"
ICON_ICO_PATH = ASSETS_DIR / "winlens.ico"
ICON_PNG_PATH = ASSETS_DIR / "winlens.png"

# Hotkey settings
# Primary: Ctrl + Alt + W (avoids Windows Snipping Tool & HP Diagnostics conflicts)
DEFAULT_HOTKEY = "<ctrl>+<alt>+w"
ALTERNATIVE_HOTKEY = "<ctrl>+<shift>+w"
HOTKEY_DISPLAY = "Ctrl + Alt + W"

# Google endpoints
GOOGLE_SEARCH_URL = "https://www.google.com/search?q={query}"
GOOGLE_TRANSLATE_URL = "https://translate.google.com/?sl=auto&tl={tl}&text={text}&op=translate"
GOOGLE_LENS_UPLOAD_URL = "https://lens.google.com/v3/upload"

# Translation target language default
DEFAULT_TRANSLATE_TARGET = "en"

# Windows 11 Fluent UI Color Palette
THEME = {
    "accent": "#0078D4",
    "accent_hover": "#106EBE",
    "accent_pressed": "#005A9E",
    "bg_acrylic": "#202020",
    "surface": "#2D2D2D",
    "surface_hover": "#383838",
    "surface_border": "#454545",
    "text_primary": "#FFFFFF",
    "text_secondary": "#C8C8C8",
    "dim_mask": "rgba(0, 0, 0, 115)", # ~45% dimming outside crop area
    "badge_bg": "#1F1F1F",
    "badge_border": "#0078D4",
    "font_family": "Segoe UI Variable Display, Segoe UI, sans-serif"
}
