# PDF NoteMaster 📑 ➜ 📝

A modern, high-performance Windows desktop application built with Python, CustomTkinter, and PyMuPDF. It allows you to open any PDF document, click or drag to highlight words and phrases, and automatically capture them into a synchronized multilingual Notepad panel.

---

## ✨ Features

1. **Open Any PDF Document**
   - Fast, high-DPI page rendering with smooth zooming (50% to 300%), Fit Width, and Fit Page.
   - Convenient page navigation: Previous / Next, Jump to specific page, keyboard navigation (`◀` / `▶`).

2. **Instant Word & Phrase Selection to Notepad**
   - **Click-to-Add**: Simply click on any word anywhere on the PDF page to highlight it and immediately append it to the Notepad.
   - **Drag-to-Select**: Click and drag a selection rectangle across multiple words, sentences, or paragraphs to highlight the region and extract all words in reading order.
   - **Visual Highlighter Overlay**: Renders clean, translucent highlights (Yellow, Green, Cyan, Pink, Violet) directly on the PDF canvas.
   - **Auto-Add Switch**: Toggle between automatic capture on click/drag or manual selection.

3. **All-Language & Multi-Script Support (UTF-8)**
   - Powered by PyMuPDF's font decoding and Unicode ToUnicode CMaps.
   - Fully supports **Latin**, **Cyrillic** (Russian, Ukrainian), **CJK** (Chinese, Japanese, Korean), **Arabic & Hebrew** (RTL), **Indic scripts** (Hindi, Bengali), and European accented characters without text corruption or tofu glyphs.
   - Text files export with clean UTF-8 encoding.

4. **Synchronized Notepad Panel**
   - Flexible formatting modes:
     - *Line by Line*
     - *Bullet List (`• `)*
     - *Numbered List (`1., 2...`)*
     - *With Page Citation (`[Page X] word`)*
     - *Space Separated*
     - *Comma Separated*
   - Editable text area: Type notes freely, edit captured words, add separators (`↵ Separator`).
   - Quick toolbar: **📋 Copy All** to clipboard, **💾 Save Notes** (`.txt`, `.md`), **🗑️ Clear Notes**.
   - Real-time live counters: `Items`, `Words`, and `Characters`.

5. **Custom Application Icon & Windows Integration**
   - AI-generated custom icon packaged into multi-resolution `app_icon.ico` and `app_icon.png`.
   - Windows AppUserModelID configured for native taskbar grouping and icon display.
   - One-click launcher: `Launch_PDF_NotePad.bat`.
   - Desktop shortcut: `C:\Users\abuha\Desktop\PDF NoteMaster.lnk`.

---

## 🚀 How to Run

### Option 1: Desktop Shortcut
Double-click the **PDF NoteMaster** shortcut on your Windows Desktop.

### Option 2: Batch Launcher
Double-click `Launch_PDF_NotePad.bat` inside `C:\Users\abuha\.gemini\antigravity\scratch\pdf_note_extractor`.

### Option 3: Terminal
```powershell
cd C:\Users\abuha\.gemini\antigravity\scratch\pdf_note_extractor
py main.py
```

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + O` | Open PDF File Dialog |
| `Ctrl + S` | Save Notes to File (`.txt` / `.md`) |
| `Ctrl + C` | Copy All Notes to Clipboard |
| `Left Arrow` | Previous Page |
| `Right Arrow` | Next Page |
| `Ctrl + Mouse Wheel` | Zoom In / Out |
| `Shift + Mouse Wheel` | Scroll Horizontally |
| `F1` | Show Help Guide |
