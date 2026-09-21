"""
Main Application Entry Point for PDF NoteMaster
A modern Windows desktop application for reading PDFs, extracting words & phrases
with a single click or drag, and managing notes across all languages.
"""

import os
import sys
import ctypes

# Ensure console and internal strings use UTF-8 on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image, ImageTk

from pdf_engine import PDFEngine
from pdf_viewer import PDFViewer
from notepad_panel import NotepadPanel

class PDFNoteMasterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 1. Windows Taskbar AppUserModelID Setup
        self._setup_windows_app_id()
        
        # 2. Window Properties
        self.title("PDF NoteMaster - Multilingual PDF Reader & Quick NotePad")
        self.geometry("1280x800")
        self.minsize(960, 600)
        
        # App root directory
        self.app_dir = os.path.dirname(os.path.abspath(__file__))
        self.assets_dir = os.path.join(self.app_dir, "assets")
        
        # 3. Load & Apply Icon
        self._load_app_icon()
        
        # 4. Initialize Core Engine
        self.engine = PDFEngine()
        
        # 5. Build UI Layout
        self._build_top_bar()
        self._build_main_split()
        self._build_status_bar()
        
        # 6. Global Keybindings
        self.bind("<Control-o>", lambda e: self.viewer.open_file_dialog())
        self.bind("<Control-s>", lambda e: self.notepad.save_to_file())
        self.bind("<Control-c>", lambda e: self.notepad.copy_all())
        self.bind("<Left>", lambda e: self.viewer.prev_page())
        self.bind("<Right>", lambda e: self.viewer.next_page())
        self.bind("<F1>", lambda e: self.show_help())
        
        # Check if a sample PDF exists and offer/load it or update status
        sample_path = os.path.join(self.assets_dir, "multilingual_sample.pdf")
        if os.path.exists(sample_path):
            self.viewer.load_pdf(sample_path)
            self.set_status("Loaded multilingual sample document. Click any word or drag across text to add to notes!")
        else:
            self.set_status("Ready. Click 'Open PDF' to begin reading and taking notes.")

    def _setup_windows_app_id(self):
        """Ensures the Windows taskbar displays our custom icon rather than Python's default."""
        try:
            myappid = 'antigravity.pdfnotemaster.multilingual.1.0'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except Exception:
            pass

    def _load_app_icon(self):
        """Loads and applies the generated icon to window titlebar and taskbar."""
        ico_path = os.path.join(self.assets_dir, "app_icon.ico")
        png_path = os.path.join(self.assets_dir, "app_icon.png")
        
        if os.path.exists(ico_path):
            try:
                self.iconbitmap(ico_path)
            except Exception:
                pass
                
        if os.path.exists(png_path):
            try:
                icon_img = Image.open(png_path)
                self.tk_icon = ImageTk.PhotoImage(icon_img.resize((32, 32), Image.Resampling.LANCZOS))
                self.iconphoto(False, self.tk_icon)
            except Exception:
                pass

    def _build_top_bar(self):
        """Creates the sleek top application header."""
        self.top_bar = ctk.CTkFrame(self, height=48, corner_radius=0, fg_color=("gray90", "gray14"))
        self.top_bar.pack(fill="x", side="top")
        
        # App Logo & Name
        png_path = os.path.join(self.assets_dir, "app_icon.png")
        if os.path.exists(png_path):
            try:
                logo_pil = Image.open(png_path).resize((26, 26), Image.Resampling.LANCZOS)
                self.logo_img = ctk.CTkImage(light_image=logo_pil, dark_image=logo_pil, size=(26, 26))
                logo_label = ctk.CTkLabel(self.top_bar, image=self.logo_img, text="")
                logo_label.pack(side="left", padx=(14, 8), pady=8)
            except Exception:
                pass
                
        app_title = ctk.CTkLabel(
            self.top_bar,
            text="PDF NoteMaster",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold")
        )
        app_title.pack(side="left", padx=(0, 6), pady=8)
        
        version_badge = ctk.CTkLabel(
            self.top_bar,
            text="v1.0 Multilingual",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            fg_color=("gray80", "gray25"),
            corner_radius=4,
            padx=6,
            pady=1
        )
        version_badge.pack(side="left", padx=(0, 15), pady=8)
        
        # Load Sample Button
        self.sample_btn = ctk.CTkButton(
            self.top_bar,
            text="🌐 Load Multilingual Sample",
            command=self.load_sample_pdf,
            width=175,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray35"),
            text_color=("black", "white")
        )
        self.sample_btn.pack(side="left", padx=5, pady=8)
        
        # Right Side: Help & Theme Toggle
        self.help_btn = ctk.CTkButton(
            self.top_bar,
            text="❓ Help / Guide",
            command=self.show_help,
            width=100,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            text_color=("black", "white")
        )
        self.help_btn.pack(side="right", padx=(5, 14), pady=8)
        
        self.theme_switch = ctk.CTkSwitch(
            self.top_bar,
            text="Dark Mode",
            command=self.toggle_theme,
            font=ctk.CTkFont(size=11),
            width=40,
            height=20
        )
        self.theme_switch.select()  # Default to Dark Mode
        self.theme_switch.pack(side="right", padx=10, pady=8)

    def _build_main_split(self):
        """Creates the side-by-side layout: PDF Viewer (Left) and Notepad (Right)."""
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=8, pady=4)
        
        # Configure grid columns: Left 65%, Right 35%
        self.main_container.grid_columnconfigure(0, weight=65)
        self.main_container.grid_columnconfigure(1, weight=35)
        self.main_container.grid_rowconfigure(0, weight=1)
        
        # Left Pane: PDF Viewer
        self.viewer = PDFViewer(
            self.main_container,
            engine=self.engine,
            on_text_selected=self.on_text_captured,
            status_callback=self.set_status
        )
        self.viewer.grid(row=0, column=0, sticky="nsew", padx=(0, 4), pady=0)
        
        # Right Pane: Notepad
        self.notepad = NotepadPanel(
            self.main_container,
            status_callback=self.set_status
        )
        self.notepad.grid(row=0, column=1, sticky="nsew", padx=(4, 0), pady=0)

    def _build_status_bar(self):
        """Bottom status bar with message and encoding badges."""
        self.status_bar = ctk.CTkFrame(self, height=26, corner_radius=0, fg_color=("gray88", "gray16"))
        self.status_bar.pack(fill="x", side="bottom")
        
        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Ready",
            font=ctk.CTkFont(size=11),
            anchor="w"
        )
        self.status_label.pack(side="left", padx=12, pady=3)
        
        # Badges on right
        lang_badge = ctk.CTkLabel(
            self.status_bar,
            text="All Languages (UTF-8) ✓",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=("#2B8A3E", "#40C057")
        )
        lang_badge.pack(side="right", padx=14, pady=3)

    def set_status(self, text: str):
        """Updates the status bar message."""
        self.status_label.configure(text=text)

    def on_text_captured(self, text: str, page_num: int):
        """Callback invoked when user clicks a word or drags a selection on the PDF."""
        if not text:
            return
            
        if self.notepad.is_auto_add_enabled():
            self.notepad.add_word(text, page_num)
        else:
            self.set_status(f"Selected: '{text}' (Auto-add is OFF)")

    def load_sample_pdf(self):
        """Loads the included multilingual sample PDF."""
        sample_path = os.path.join(self.assets_dir, "multilingual_sample.pdf")
        if os.path.exists(sample_path):
            self.viewer.load_pdf(sample_path)
        else:
            messagebox.showwarning("File Missing", "Multilingual sample PDF was not found.")

    def toggle_theme(self):
        """Switches between Dark and Light mode."""
        if self.theme_switch.get():
            ctk.set_appearance_mode("Dark")
            self.viewer.canvas.configure(bg="#2B2B2B")
        else:
            ctk.set_appearance_mode("Light")
            self.viewer.canvas.configure(bg="#E5E5E5")
        self.viewer.render_current_page()

    def show_help(self):
        """Shows user guide and keyboard shortcuts."""
        help_text = (
            "PDF NoteMaster - Quick Guide\n\n"
            "1. OPEN A PDF:\n"
            "   Click 'Open PDF' or press Ctrl+O to browse any PDF.\n\n"
            "2. ADD WORDS TO NOTEPAD:\n"
            "   • Click any Word: Instantly highlights the word and appends it to the Notepad!\n"
            "   • Drag across Text: Highlights phrases/sentences and extracts them in reading order.\n"
            "   • Formatting Options: Choose Bullet list, Numbered, Line-by-Line, or Page Tag.\n\n"
            "3. MULTILINGUAL SUPPORT:\n"
            "   • Supports Latin, Cyrillic, Chinese, Japanese, Korean, Arabic, Hebrew, Hindi, etc.\n"
            "   • Full UTF-8 Unicode encoding throughout.\n\n"
            "4. SHORTCUTS:\n"
            "   • Ctrl + O : Open PDF\n"
            "   • Ctrl + S : Save Notes (.txt / .md)\n"
            "   • Ctrl + C : Copy all notes to clipboard\n"
            "   • Left / Right Arrow : Previous / Next Page\n"
            "   • Ctrl + Mouse Wheel : Zoom In / Out\n"
            "   • F1 : Show this Help dialog\n"
        )
        messagebox.showinfo("PDF NoteMaster Guide", help_text)

def main():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    app = PDFNoteMasterApp()
    app.mainloop()

if __name__ == "__main__":
    main()
