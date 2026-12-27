"""
Main Application Entry Point for PDF NoteMaster Studio
Hardware-accelerated Modern Glassmorphism Desktop UI powered by Edge WebView2 (pywebview)
and PyMuPDF Unicode text extraction engine.
"""

import os
import sys
import base64
import ctypes

# Safely configure UTF-8 streams when console handles exist (safe for --noconsole EXE)
if sys.platform == "win32":
    for _sname in ("stdout", "stderr"):
        _stream = getattr(sys, _sname, None)
        if _stream is not None and hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

import webview
from pdf_engine import PDFEngine


def get_base_dir() -> str:
    """Resolves root directory in both Python source and PyInstaller frozen EXE."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.executable)))
    return os.path.dirname(os.path.abspath(__file__))


def get_resource_dir(folder_name: str) -> str:
    candidates = [
        os.path.join(get_base_dir(), folder_name),
        os.path.join(os.path.dirname(os.path.abspath(sys.executable)), folder_name),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), folder_name),
    ]
    for path in candidates:
        if os.path.isdir(path):
            return path
    return candidates[0]


def _hex_to_colorref(hex_color: str) -> int:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (b << 16) | (g << 8) | r


def apply_win11_dwm_styling(
    hwnd: int,
    is_dark: bool = True,
    ico_path: str | None = None,
    caption_hex: str | None = None,
    border_hex: str | None = None,
):
    """Applies Windows 11 DWM rounded corners, matching ambience titlebar, and custom taskbar icon."""
    if sys.platform != "win32" or not hwnd:
        return
    try:
        dwmapi = ctypes.windll.dwmapi

        # Immersive dark mode (20)
        dark_val = ctypes.c_int(1 if is_dark else 0)
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark_val), ctypes.sizeof(dark_val))

        # Rounded window corners (33 -> DWMWCP_ROUND = 2)
        corner_pref = ctypes.c_int(2)
        dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner_pref), ctypes.sizeof(corner_pref))

        # Seamless caption & border colors matching active spatial ambience
        cap_hex = caption_hex or ("#110D29" if is_dark else "#DCEBFF")
        brd_hex = border_hex or ("#3B2D70" if is_dark else "#93C5FD")
        cap_col = ctypes.c_int(_hex_to_colorref(cap_hex))
        brd_col = ctypes.c_int(_hex_to_colorref(brd_hex))
        dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(cap_col), ctypes.sizeof(cap_col))
        dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(brd_col), ctypes.sizeof(brd_col))

        # Apply native Win32 big & small window icons
        if ico_path and os.path.exists(ico_path):
            user32 = ctypes.windll.user32
            hicon_big = user32.LoadImageW(None, ico_path, 1, 48, 48, 0x0010)
            hicon_small = user32.LoadImageW(None, ico_path, 1, 16, 16, 0x0010)
            if hicon_big:
                user32.SendMessageW(hwnd, 0x0080, 1, hicon_big)
            if hicon_small:
                user32.SendMessageW(hwnd, 0x0080, 0, hicon_small)
    except Exception:
        pass


def set_hwnd_opacity(hwnd: int, alpha: float):
    """Applies smooth Win32 layered window translucency (0.80 - 1.00)."""
    if sys.platform != "win32" or not hwnd:
        return
    try:
        alpha = max(0.80, min(1.0, float(alpha)))
        user32 = ctypes.windll.user32
        GWL_EXSTYLE = -20
        WS_EX_LAYERED = 0x00080000
        LWA_ALPHA = 0x00000002
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if alpha >= 0.999:
            user32.SetLayeredWindowAttributes(hwnd, 0, 255, LWA_ALPHA)
        else:
            if not (style & WS_EX_LAYERED):
                user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED)
            user32.SetLayeredWindowAttributes(hwnd, 0, int(round(alpha * 255)), LWA_ALPHA)
    except Exception:
        pass


class PDFBridgeAPI:
    """Clean JSON-RPC bridge exposed to the WebView2 Glassmorphism frontend."""

    def __init__(self, assets_dir: str):
        self._window = None
        self._hwnd = 0
        self._assets_dir = assets_dir
        self._engine = PDFEngine()
        self._ico_path = os.path.join(assets_dir, "app_icon.ico")

    def _attach_window(self, window):
        self._window = window

    def _resolve_hwnd(self) -> int:
        if self._hwnd:
            return self._hwnd
        try:
            if self._window is not None and getattr(self._window, "native", None) is not None:
                handle = getattr(self._window.native, "Handle", None)
                if handle is not None:
                    self._hwnd = int(handle.ToInt64())
                    return self._hwnd
        except Exception:
            pass
        if sys.platform == "win32":
            try:
                self._hwnd = int(
                    ctypes.windll.user32.FindWindowW(None, "PDF NoteMaster Studio")
                )
            except Exception:
                pass
        return self._hwnd

    def _build_page_payload(self, page_num: int, dpi_scale: float = 2.0) -> dict:
        rendered = self._engine.render_page_png_b64(page_num, dpi_scale=dpi_scale)
        raw_words = self._engine.get_words(page_num)
        words = [
            [
                round(w[0], 2),
                round(w[1], 2),
                round(w[2], 2),
                round(w[3], 2),
                w[4],
                w[5],
                w[6],
                w[7],
            ]
            for w in raw_words
        ]
        rendered["words"] = words
        rendered["pageNum"] = page_num
        return rendered

    def _load_document(self, file_path: str) -> dict:
        self._engine.open_document(file_path)
        return {
            "isOpen": True,
            "filePath": file_path,
            "fileName": os.path.basename(file_path),
            "pageCount": self._engine.page_count,
            "pageNum": 0,
            "pageData": self._build_page_payload(0, dpi_scale=2.0),
        }

    def get_initial_state(self) -> dict:
        logo_url = None
        png_path = os.path.join(self._assets_dir, "app_icon.png")
        if os.path.exists(png_path):
            try:
                with open(png_path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                    logo_url = f"data:image/png;base64,{b64}"
            except Exception:
                pass

        doc_payload = {"isOpen": False}
        for sample_name in ("multilingual_sample.pdf", "sample_multilingual.pdf"):
            candidate = os.path.join(self._assets_dir, sample_name)
            if os.path.exists(candidate):
                try:
                    doc_payload = self._load_document(candidate)
                    break
                except Exception:
                    pass

        return {"logoDataUrl": logo_url, "doc": doc_payload}

    def open_pdf_dialog(self) -> dict:
        if not self._window:
            return {"isOpen": False}
        dialog_type = getattr(webview, "FileDialog", None)
        open_mode = dialog_type.OPEN if dialog_type else webview.OPEN_DIALOG
        result = self._window.create_file_dialog(
            open_mode,
            allow_multiple=False,
            file_types=("PDF Documents (*.pdf)", "All Files (*.*)"),
        )
        if not result:
            return {"isOpen": False}
        chosen = result[0] if isinstance(result, (list, tuple)) else result
        if not chosen:
            return {"isOpen": False}
        try:
            return self._load_document(str(chosen))
        except Exception as e:
            return {"isOpen": False, "error": str(e)}

    def load_sample_pdf(self) -> dict:
        for sample_name in ("multilingual_sample.pdf", "sample_multilingual.pdf"):
            candidate = os.path.join(self._assets_dir, sample_name)
            if os.path.exists(candidate):
                try:
                    return self._load_document(candidate)
                except Exception as e:
                    return {"isOpen": False, "error": str(e)}
        return {"isOpen": False, "error": "Sample PDF not found in assets."}

    def get_page_data(self, page_num: int, dpi_scale: float = 2.0) -> dict:
        if not self._engine.is_open():
            return {"error": "No PDF open"}
        try:
            return self._build_page_payload(int(page_num), float(dpi_scale))
        except Exception as e:
            return {"error": str(e)}

    def get_thumbnails(self, max_pages: int = 60) -> list:
        if not self._engine.is_open():
            return []
        limit = min(int(max_pages), self._engine.page_count)
        thumbs = []
        for idx in range(limit):
            try:
                rendered = self._engine.render_page_png_b64(idx, dpi_scale=0.28)
                thumbs.append({"pageNum": idx, "dataUrl": rendered["dataUrl"]})
            except Exception:
                pass
        return thumbs

    def get_word_at(self, page_num: int, pdf_x: float, pdf_y: float):
        if not self._engine.is_open():
            return None
        w = self._engine.get_word_at_point(int(page_num), float(pdf_x), float(pdf_y))
        if not w:
            return None
        return [round(w[0], 2), round(w[1], 2), round(w[2], 2), round(w[3], 2), w[4]]

    def extract_selection(
        self, page_num: int, x0: float, y0: float, x1: float, y1: float
    ) -> dict:
        if not self._engine.is_open():
            return {"text": "", "rects": []}
        text, rects = self._engine.get_text_in_selection(
            int(page_num), float(x0), float(y0), float(x1), float(y1)
        )
        clean_rects = [[round(r[0], 2), round(r[1], 2), round(r[2], 2), round(r[3], 2)] for r in rects]
        return {"text": text, "rects": clean_rects}

    def search_page(self, page_num: int, query: str) -> list:
        if not self._engine.is_open() or not query:
            return []
        rects = self._engine.search_text(int(page_num), str(query))
        return [[round(r.x0, 2), round(r.y0, 2), round(r.x1, 2), round(r.y1, 2)] for r in rects]

    def save_notes_dialog(self, content: str) -> dict:
        if not self._window or not content:
            return {"saved": False}
        dialog_type = getattr(webview, "FileDialog", None)
        save_mode = dialog_type.SAVE if dialog_type else webview.SAVE_DIALOG
        result = self._window.create_file_dialog(
            save_mode,
            save_filename="extracted_notes.txt",
            file_types=("Text Document (*.txt)", "Markdown Document (*.md)", "All Files (*.*)"),
        )
        if not result:
            return {"saved": False}
        target = result[0] if isinstance(result, (list, tuple)) else result
        if not target:
            return {"saved": False}
        try:
            with open(str(target), "w", encoding="utf-8") as f:
                f.write(content.rstrip() + "\n")
            return {"saved": True, "path": str(target)}
        except Exception as e:
            return {"saved": False, "error": str(e)}

    def copy_to_clipboard(self, content: str) -> bool:
        try:
            import tkinter as tk
            r = tk.Tk()
            r.withdraw()
            r.clipboard_clear()
            r.clipboard_append(content)
            r.update()
            r.destroy()
            return True
        except Exception:
            return False

    def set_window_opacity(self, alpha: float) -> bool:
        hwnd = self._resolve_hwnd()
        set_hwnd_opacity(hwnd, float(alpha))
        return True

    def set_window_theme(self, is_dark: bool) -> bool:
        hwnd = self._resolve_hwnd()
        apply_win11_dwm_styling(hwnd, is_dark=bool(is_dark), ico_path=self._ico_path)
        return True

    def set_window_ambience(self, is_dark: bool, caption_hex: str, border_hex: str) -> bool:
        hwnd = self._resolve_hwnd()
        apply_win11_dwm_styling(
            hwnd,
            is_dark=bool(is_dark),
            ico_path=self._ico_path,
            caption_hex=str(caption_hex),
            border_hex=str(border_hex),
        )
        return True


def _setup_windows_taskbar_id():
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "antigravity.pdfnotemaster.studio.3.2"
            )
        except Exception:
            pass


def _get_safe_window_bounds() -> tuple[int, int, int, int]:
    """Calculates DPI-aware logical window bounds comfortably inside the Windows work area."""
    if sys.platform == "win32":
        try:
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            rect = wintypes.RECT()
            # SPI_GETWORKAREA = 0x0030 (excludes Windows Taskbar)
            user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
            dpi = user32.GetDpiForSystem() or 96
            scale = dpi / 96.0
            avail_w = int((rect.right - rect.left) / scale)
            avail_h = int((rect.bottom - rect.top) / scale)
            w = min(1200, max(960, avail_w - 44))
            h = min(680, max(560, avail_h - 36))
            x = max(10, int(rect.left / scale) + (avail_w - w) // 2)
            y = max(8, int(rect.top / scale) + (avail_h - h) // 2)
            return (w, h, x, y)
        except Exception:
            pass
    return (1180, 670, 60, 40)


def create_app_window():
    _setup_windows_taskbar_id()

    assets_dir = get_resource_dir("assets")
    ui_dir = get_resource_dir("ui")
    index_path = os.path.join(ui_dir, "index.html")
    ico_path = os.path.join(assets_dir, "app_icon.ico")

    bridge = PDFBridgeAPI(assets_dir=assets_dir)
    win_w, win_h, win_x, win_y = _get_safe_window_bounds()

    window = webview.create_window(
        title="PDF NoteMaster Studio",
        url=index_path,
        js_api=bridge,
        width=win_w,
        height=win_h,
        x=win_x,
        y=win_y,
        min_size=(940, 550),
        background_color="#110D29",
        text_select=False,
    )
    bridge._attach_window(window)

    def _on_shown():
        hwnd = bridge._resolve_hwnd()
        apply_win11_dwm_styling(
            hwnd,
            is_dark=True,
            ico_path=ico_path,
            caption_hex="#110D29",
            border_hex="#3B2D70",
        )

    window.events.shown += _on_shown
    return window, bridge, ico_path


def main():
    window, bridge, ico_path = create_app_window()
    start_kwargs = {"gui": "edgechromium", "debug": False}
    if os.path.exists(ico_path):
        start_kwargs["icon"] = ico_path
    webview.start(**start_kwargs)


if __name__ == "__main__":
    main()
