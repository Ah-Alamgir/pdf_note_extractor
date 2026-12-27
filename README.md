# PDF NoteMaster Studio — Modern Glassmorphism Edition

A modern, hardware-accelerated Windows desktop application built with **Python**, **Edge WebView2 (`pywebview`)**, and **PyMuPDF**. Features a true GPU-accelerated **Spatial Glassmorphism UI** (`backdrop-filter: blur(28px)`), crisp Lucide vector icons, collapsible page thumbnails, hover word boundary previews, translucent highlights, and a dual-mode **Editor + Clippings Card** multilingual NotePad.

---

## ✨ Key Modern UI Features

1. **Hardware-Accelerated Spatial Glassmorphism**
   - Real GPU-blurred frosted glass surfaces floating over animated Aurora light orbs.
   - Crisp 1px specular borders, custom slim scrollbars, floating glass toast notifications, and seamless Windows 11 DWM Dark/Light rounded window frames.
   - Live **Window Frost** translucency popover (`82%–100%`) and one-click **Obsidian Dark / Frosted Quartz Light** theme switching.

2. **Pro Interactive PDF Stage**
   - **Collapsible Page Thumbnail Rail**: Preview and jump across pages quickly.
   - **Hover Word Preview**: Subtle sky-blue glass outline previews the exact word under your cursor before clicking.
   - **Click & Marquee Extraction**: Single-click any word or drag a frosted glass selection box across sentences/paragraphs to highlight in 5 tints (Amber, Emerald, Sky, Rose, Violet) and capture into your NotePad.
   - **Live In-Page Search (`Ctrl + F`)** & **Smooth Zoom (`50%–300%`, `Fit`)**.

3. **Dual-Mode Smart NotePad (`Editor` + `Clips`)**
   - **Draggable Split Resizer**: Freely adjust the width ratio between the PDF stage and NotePad.
   - **Editor View**: Distraction-free UTF-8 canvas supporting *Line by Line*, *Bullet List*, *Numbered*, *Page Citation (`[Page X]`)*, *Comma*, and *Space* presets.
   - **Clips Card View**: Every captured snippet appears as a color-coded frosted glass card with a clickable **`Page X`** jump-back chip, single-clip copy, and delete button.
   - **Lossless All-Language UTF-8**: Supports Bengali (বাংলা), English, Arabic, Hindi, CJK, Cyrillic, and European scripts.

---

## 🚀 How to Install, Run & Build

### Windows Installer (`.exe`) — Recommended
Download **`PDF_NoteMaster_Setup.exe`** from the latest [GitHub Release](https://github.com/Ah-Alamgir/pdf_note_extractor/releases/latest) and run it to install **PDF NoteMaster Studio** with Start Menu / Desktop shortcuts and a built-in uninstaller.

- **System Requirements:** Windows 10/11 (64-bit) with **Microsoft Edge WebView2 Runtime** (pre-installed on Windows 11).
- **Note:** Because the installer is unsigned, Windows SmartScreen may show a warning on first run — click **More info → Run anyway**.

### Instant Launch from Source
Double-click `Launch_PDF_NotePad.bat` or run:
```powershell
py -3.14 main.py
```

### Build Windows Installer (`.exe`)
Requires Python 3.14, PyInstaller, and [Inno Setup 6](https://jrsoftware.org/isinfo.php):
```powershell
build_installer.bat
```
Outputs `installer\PDF_NoteMaster_Setup.exe`.

### Build Portable Standalone (`.exe`)
```powershell
build_exe.bat
```
Outputs `dist\PDF_NoteMaster.exe`.
