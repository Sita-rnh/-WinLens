# WinLens (Screen Snipping & Google Lens / Search Utility)

**WinLens** is a modern Windows 11 desktop utility inspired by Google Lens and Windows Snipping Tool. It provides instant screen capture, high-accuracy Windows Native OCR, and one-click actions: **Copy Text**, **Translate**, **Search with Google**, and **Reverse Search with Google Lens**.

---

## ✨ Features

- **🌐 Global Hotkey Activation**: Instant overlay activation anywhere in Windows using **`Ctrl + Alt + W`** (conflict-free on all systems including HP Diagnostics and Windows native shortcuts).
- **📌 Top Quick Launch Mini Bar**:
  - A sleek Windows 11 rounded pill widget docked at the top center of your screen.
  - Allows one-click snipping with mouse, or can be minimized to the system tray (`✕`).
- **🎯 Full-Screen Snipping Overlay**:
  - Multi-monitor virtual desktop support.
  - Smooth translucent dimming mask with crosshair cursor.
  - Rubber-band selection box with real-time `W × H px` dimension badges and accent corner handles.
- **🚀 Floating Windows 11 Fluent Toolbar**:
  - Automatically pops up adjacent or directly underneath the cropped selection box.
  - Smart viewport boundary detection (avoids off-screen clipping).
- **📋 [ Copy Text ] (OCR)**:
  - Powered by **Windows 11 Native OCR** (`Windows.Media.Ocr.OcrEngine`) via an async non-blocking bridge.
  - Sub-second execution (~0.8s), zero required downloads, works out-of-the-box on Windows 10/11.
  - Optional `pytesseract` fallback support.
  - Copies recognized text directly to the Windows Clipboard with a toast notification.
- **🌐 [ Translate ]**:
  - Automatically extracts text from the cropped area and opens Google Translate (`https://translate.google.com/`) in your default web browser with auto-detection.
- **🔍 [ Search with Google ]**:
  - If text is present, queries Google Search with the extracted text query.
  - If visual-only, seamlessly invokes Google Lens image search.
- **📷 [ Google Lens ]**:
  - Directly uploads the cropped screen region to Google Lens (`https://lens.google.com/v3/upload`).
  - Resolves the 303 redirect and opens the interactive Google Lens results page in your default browser.
- **💾 [ Save ]**:
  - One-click export to PNG/JPEG file.
- **🔔 Windows 11 Fluent Toast Notifications**:
  - Elegant non-intrusive floating toasts confirming clipboard copy and web actions.
- **📌 Windows System Tray Integration**:
  - Multi-resolution Windows native icon (`winlens.ico`: 16, 20, 24, 32, 48, 64, 128, 256 px).
  - Explicit Windows `AppUserModelID` registration.
  - Right-click menu for quick snipping, toggling Quick Launch Bar, opening Google Lens, and exiting.

---

## 🛠️ Architecture

```
WinLens/
├── run.py                    # Application launcher
├── requirements.txt          # Python dependencies
├── winlens/
│   ├── config.py             # Hotkey, endpoints, and Fluent UI styling palette
│   ├── hotkey.py             # Global keyboard listener using pynput with Qt signal bridging
│   ├── app.py                # Main application lifecycle & System Tray manager
│   ├── assets/
│   │   ├── winlens.ico       # Multi-resolution Windows system tray icon
│   │   └── winlens.png       # High-res icon asset
│   ├── ocr/
│   │   ├── engine.py         # Unified OCR manager (Windows Native + pytesseract)
│   │   └── win_ocr.ps1       # Windows PowerShell 5.1 WinRT AsTask OCR script
│   ├── services/
│   │   ├── screen.py         # Multi-monitor screen capture & DPI-aware cropping via MSS & Pillow
│   │   ├── google.py         # Google Lens multipart upload, Google Search, and Translate
│   │   └── clipboard.py      # Windows clipboard and image export helpers
│   └── ui/
│       ├── overlay.py        # Fullscreen transparent snipping canvas & painter
│       ├── toolbar.py        # Windows 11 Fluent style floating action bar
│       ├── toast.py          # Translucent floating notification badge
│       ├── tray.py           # Multi-resolution system tray icon and context menu
│       └── minibar.py        # Floating top Quick Launch pill widget
```

---

## 🚀 Quick Start

### 1. Requirements
- **OS**: Windows 10 / Windows 11 (64-bit)
- **Python**: 3.10+ (Tested on Python 3.12)
- **PowerShell**: Windows PowerShell 5.1 (`powershell.exe`, pre-installed on Windows 10/11)

### 2. Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch WinLens
Run:
```bash
python run.py
```
You will see:
1. The **WinLens icon** in the Windows System Tray (Taskbar Notification area / `^` overflow).
2. The **Quick Launch pill widget** at the top center of your screen (`📸 Snip (Ctrl+Alt+W)`).
3. A Windows balloon notification confirming WinLens is active.

---

## ⌨️ Shortcuts & Controls

| Shortcut / Action | Function |
| :--- | :--- |
| **`Ctrl + Alt + W`** | Global hotkey to activate Screen Snipping Overlay |
| **Quick Launch Bar** | Click `📸 Snip` at the top of your screen |
| **Click + Drag** | Draw crop selection box on screen |
| **`Escape`** | Cancel and dismiss snipping overlay |
| **System Tray Icon** | Single or double click to activate overlay |
| **Tray Context Menu** | Right click tray icon to toggle Quick Launch Bar or Exit |
