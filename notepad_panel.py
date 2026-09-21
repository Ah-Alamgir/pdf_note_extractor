"""
Notepad Panel Component for Multilingual PDF Reader & NotePad
Provides a modern text editor and clipping manager with formatting modes,
live counters, clipboard copying, and UTF-8 file export.
"""

import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

class NotepadPanel(ctk.CTkFrame):
    def __init__(self, master, status_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.status_callback = status_callback
        self.item_count = 0
        
        # Format modes
        self.format_modes = [
            "Line by Line",
            "Bullet List (•)",
            "Numbered List (1, 2...)",
            "With Page Tag ([P.1] ...)",
            "Space Separated",
            "Comma Separated"
        ]
        self.current_format = ctk.StringVar(value="Line by Line")
        self.auto_add_var = ctk.BooleanVar(value=True)
        self.timestamp_var = ctk.BooleanVar(value=False)
        
        self._create_widgets()
        
    def _create_widgets(self):
        # 1. Header Toolbar
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="📝 Notepad / Clippings",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold")
        )
        self.title_label.pack(side="left")
        
        self.stats_badge = ctk.CTkLabel(
            self.header_frame,
            text="Items: 0 | Words: 0",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            fg_color=("gray85", "gray25"),
            corner_radius=6,
            padx=8,
            pady=2
        )
        self.stats_badge.pack(side="right")
        
        # 2. Options Control Bar
        self.options_frame = ctk.CTkFrame(self, fg_color=("gray92", "gray17"), corner_radius=8)
        self.options_frame.pack(fill="x", padx=10, pady=5)
        
        # Format Selector
        fmt_label = ctk.CTkLabel(self.options_frame, text="Format:", font=ctk.CTkFont(size=12))
        fmt_label.pack(side="left", padx=(8, 4), pady=6)
        
        self.fmt_menu = ctk.CTkOptionMenu(
            self.options_frame,
            values=self.format_modes,
            variable=self.current_format,
            width=165,
            height=28,
            font=ctk.CTkFont(size=11),
            dropdown_font=ctk.CTkFont(size=11)
        )
        self.fmt_menu.pack(side="left", padx=4, pady=6)
        
        # Auto-Add Switch
        self.auto_switch = ctk.CTkSwitch(
            self.options_frame,
            text="Auto-Add",
            variable=self.auto_add_var,
            font=ctk.CTkFont(size=11, weight="bold"),
            width=40,
            height=20
        )
        self.auto_switch.pack(side="right", padx=10, pady=6)
        
        # 3. Main Text Area
        self.textbox = ctk.CTkTextbox(
            self,
            wrap="word",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            undo=True,
            corner_radius=8
        )
        self.textbox.pack(fill="both", expand=True, padx=10, pady=5)
        self.textbox.bind("<KeyRelease>", self._update_stats)
        
        # Context Menu for right click
        self._setup_context_menu()
        
        # 4. Action Buttons Footer
        self.footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.footer_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        self.copy_btn = ctk.CTkButton(
            self.footer_frame,
            text="📋 Copy All",
            command=self.copy_all,
            width=90,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.copy_btn.pack(side="left", padx=(0, 5))
        
        self.save_btn = ctk.CTkButton(
            self.footer_frame,
            text="💾 Save Notes",
            command=self.save_to_file,
            width=95,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("#2B8A3E", "#2F9E44"),
            hover_color=("#237032", "#2B8A3E")
        )
        self.save_btn.pack(side="left", padx=5)
        
        self.newline_btn = ctk.CTkButton(
            self.footer_frame,
            text="↵ Separator",
            command=self.add_separator,
            width=85,
            height=30,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray30"),
            hover_color=("gray65", "gray40"),
            text_color=("black", "white")
        )
        self.newline_btn.pack(side="left", padx=5)
        
        self.clear_btn = ctk.CTkButton(
            self.footer_frame,
            text="🗑️ Clear",
            command=self.clear_notes,
            width=70,
            height=30,
            font=ctk.CTkFont(size=12),
            fg_color=("#C92A2A", "#E03131"),
            hover_color=("#A61E1E", "#C92A2A")
        )
        self.clear_btn.pack(side="right", padx=(5, 0))
        
    def _setup_context_menu(self):
        # Native Tkinter context menu with clipboard operations
        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="Cut", command=lambda: self.textbox.event_generate("<<Cut>>"))
        self.context_menu.add_command(label="Copy", command=lambda: self.textbox.event_generate("<<Copy>>"))
        self.context_menu.add_command(label="Paste", command=lambda: self.textbox.event_generate("<<Paste>>"))
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Select All", command=self.select_all)
        self.context_menu.add_command(label="Clear All", command=self.clear_notes)
        
        self.textbox.bind("<Button-3>", self._show_context_menu)
        
    def _show_context_menu(self, event):
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def select_all(self):
        self.textbox.tag_add("sel", "1.0", "end")
        return "break"

    def is_auto_add_enabled(self) -> bool:
        return self.auto_add_var.get()

    def add_word(self, word: str, page_num: int = 1):
        """
        Appends a selected word or phrase to the notepad according to the selected format.
        Full UTF-8 support across all scripts and languages.
        """
        if not word:
            return
            
        word = word.strip().replace('\xa0', ' ')
        if not word:
            return
            
        self.item_count += 1
        fmt = self.current_format.get()
        existing_content = self.textbox.get("1.0", "end").strip()
        
        if fmt == "Line by Line":
            formatted = f"{word}\n" if not existing_content else f"\n{word}\n"
        elif fmt == "Bullet List (•)":
            formatted = f"• {word}\n" if not existing_content else f"\n• {word}\n"
        elif fmt == "Numbered List (1, 2...)":
            formatted = f"{self.item_count}. {word}\n" if not existing_content else f"\n{self.item_count}. {word}\n"
        elif fmt == "With Page Tag ([P.1] ...)":
            formatted = f"[Page {page_num}] {word}\n" if not existing_content else f"\n[Page {page_num}] {word}\n"
        elif fmt == "Space Separated":
            formatted = f"{word} " if not existing_content else f" {word} "
        elif fmt == "Comma Separated":
            formatted = f"{word}" if not existing_content else f", {word}"
        else:
            formatted = f"{word}\n"
            
        self.textbox.insert("end", formatted)
        self.textbox.see("end")
        self._update_stats()
        
        if self.status_callback:
            preview = word if len(word) <= 30 else word[:27] + "..."
            self.status_callback(f"Added to notes: \"{preview}\" (Page {page_num})")

    def add_separator(self):
        """Adds a visual divider line in the notes."""
        self.textbox.insert("end", "\n--- " + "─" * 25 + " ---\n\n")
        self.textbox.see("end")
        self._update_stats()

    def copy_all(self):
        """Copies all notes to the system clipboard."""
        content = self.textbox.get("1.0", "end").strip()
        if not content:
            if self.status_callback:
                self.status_callback("Notepad is empty - nothing to copy.")
            return
            
        self.clipboard_clear()
        self.clipboard_append(content)
        self.update()  # Required on Windows to ensure clipboard persists
        
        # Temporarily show visual feedback on button
        orig_text = self.copy_btn.cget("text")
        self.copy_btn.configure(text="✓ Copied!")
        self.after(1500, lambda: self.copy_btn.configure(text=orig_text))
        
        if self.status_callback:
            self.status_callback(f"Copied {len(content)} characters to clipboard.")

    def save_to_file(self):
        """Exports the notepad contents to a .txt or .md file with UTF-8 encoding."""
        content = self.textbox.get("1.0", "end").strip()
        if not content:
            messagebox.showinfo("Save Notes", "Notepad is empty. Nothing to save.")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Save Notes As",
            defaultextension=".txt",
            filetypes=[
                ("Text File (*.txt)", "*.txt"),
                ("Markdown File (*.md)", "*.md"),
                ("All Files (*.*)", "*.*")
            ]
        )
        if not file_path:
            return
            
        try:
            # Always save with UTF-8 encoding to preserve all languages perfectly
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content + "\n")
            if self.status_callback:
                self.status_callback(f"Notes saved successfully to: {file_path}")
            messagebox.showinfo("Saved", f"Notes successfully saved to:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error Saving", f"Could not save file:\n{e}")

    def clear_notes(self):
        """Clears the notepad with confirmation."""
        content = self.textbox.get("1.0", "end").strip()
        if not content:
            return
            
        if messagebox.askyesno("Clear Notepad", "Are you sure you want to clear all notes?"):
            self.textbox.delete("1.0", "end")
            self.item_count = 0
            self._update_stats()
            if self.status_callback:
                self.status_callback("Notepad cleared.")

    def _update_stats(self, event=None):
        """Updates live item, word, and character counters."""
        text = self.textbox.get("1.0", "end").strip()
        char_count = len(text)
        # Word count works across languages
        word_count = len(text.split()) if text else 0
        self.stats_badge.configure(text=f"Items: {self.item_count} | Words: {word_count} | Chars: {char_count}")
