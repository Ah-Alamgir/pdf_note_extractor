"""
PDF Viewer Component for Multilingual PDF Reader & NotePad
Interactive Tkinter Canvas with zoom, scroll, hover cursor,
click-to-add word, drag-to-select phrases, and persistent canvas highlights.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import ImageTk
from pdf_engine import PDFEngine

class PDFViewer(ctk.CTkFrame):
    def __init__(self, master, engine: PDFEngine, on_text_selected=None, status_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.engine = engine
        self.on_text_selected = on_text_selected
        self.status_callback = status_callback
        
        # State variables
        self.current_page = 0
        self.zoom_level = 1.0  # 1.0 = 100%
        self.min_zoom = 0.5
        self.max_zoom = 3.0
        
        # Highlight settings
        self.highlight_colors = {
            "Yellow": "#FFF3BF",  # Soft warm yellow
            "Green": "#D3F9D8",   # Soft mint green
            "Cyan": "#C5F6FA",    # Soft bright cyan
            "Pink": "#FFE3E3",    # Soft coral pink
            "Purple": "#F3D9FA"   # Soft lavender
        }
        self.current_highlight_color = ctk.StringVar(value="Yellow")
        
        # Highlights store: { page_num: list of (x0, y0, x1, y1, color_hex) in PDF points }
        self.page_highlights: dict[int, list] = {}
        
        # Active canvas item IDs
        self.img_tk = None
        self.canvas_image_id = None
        self.scale_x = 1.0
        self.scale_y = 1.0
        
        # Selection drag tracking
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.drag_rect_id = None
        self.is_dragging = False
        
        self._create_widgets()
        self._bind_canvas_events()

    def _create_widgets(self):
        # 1. Top Navigation Toolbar
        self.toolbar = ctk.CTkFrame(self, fg_color=("gray92", "gray17"), corner_radius=8)
        self.toolbar.pack(fill="x", padx=10, pady=(10, 5))
        
        # Open PDF button
        self.open_btn = ctk.CTkButton(
            self.toolbar,
            text="📂 Open PDF",
            command=self.open_file_dialog,
            width=95,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.open_btn.pack(side="left", padx=(8, 12), pady=6)
        
        # Page Navigation: Prev, Label, Next, Jump
        self.prev_btn = ctk.CTkButton(
            self.toolbar,
            text="◀",
            command=self.prev_page,
            width=32,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold")
        )
        self.prev_btn.pack(side="left", padx=2, pady=6)
        
        self.page_label = ctk.CTkLabel(
            self.toolbar,
            text="Page 0 / 0",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=85
        )
        self.page_label.pack(side="left", padx=2, pady=6)
        
        self.next_btn = ctk.CTkButton(
            self.toolbar,
            text="▶",
            command=self.next_page,
            width=32,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold")
        )
        self.next_btn.pack(side="left", padx=2, pady=6)
        
        # Jump entry
        self.jump_entry = ctk.CTkEntry(
            self.toolbar,
            width=42,
            height=28,
            font=ctk.CTkFont(size=11),
            placeholder_text="#"
        )
        self.jump_entry.pack(side="left", padx=(6, 2), pady=6)
        self.jump_entry.bind("<Return>", self._jump_to_page)
        
        self.jump_btn = ctk.CTkButton(
            self.toolbar,
            text="Go",
            command=self._jump_to_page,
            width=32,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray30"),
            text_color=("black", "white")
        )
        self.jump_btn.pack(side="left", padx=2, pady=6)
        
        # Separator
        sep = ctk.CTkLabel(self.toolbar, text="|", text_color="gray50")
        sep.pack(side="left", padx=8)
        
        # Zoom Controls: [-] 100% [+]
        self.zoom_out_btn = ctk.CTkButton(
            self.toolbar,
            text="−",
            command=self.zoom_out,
            width=30,
            height=28,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.zoom_out_btn.pack(side="left", padx=2, pady=6)
        
        self.zoom_label = ctk.CTkLabel(
            self.toolbar,
            text="100%",
            font=ctk.CTkFont(size=11),
            width=48
        )
        self.zoom_label.pack(side="left", padx=2, pady=6)
        
        self.zoom_in_btn = ctk.CTkButton(
            self.toolbar,
            text="+",
            command=self.zoom_in,
            width=30,
            height=28,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.zoom_in_btn.pack(side="left", padx=2, pady=6)
        
        self.fit_width_btn = ctk.CTkButton(
            self.toolbar,
            text="Fit",
            command=self.fit_to_width,
            width=38,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray30"),
            text_color=("black", "white")
        )
        self.fit_width_btn.pack(side="left", padx=3, pady=6)
        
        # Separator
        sep2 = ctk.CTkLabel(self.toolbar, text="|", text_color="gray50")
        sep2.pack(side="left", padx=6)
        
        # Highlight Color Selector
        color_label = ctk.CTkLabel(self.toolbar, text="Color:", font=ctk.CTkFont(size=11))
        color_label.pack(side="left", padx=(2, 4))
        
        self.color_menu = ctk.CTkOptionMenu(
            self.toolbar,
            values=list(self.highlight_colors.keys()),
            variable=self.current_highlight_color,
            width=90,
            height=28,
            font=ctk.CTkFont(size=11),
            dropdown_font=ctk.CTkFont(size=11)
        )
        self.color_menu.pack(side="left", padx=2, pady=6)
        
        # Clear Highlights button
        self.clear_hl_btn = ctk.CTkButton(
            self.toolbar,
            text="🧹 Clear Marks",
            command=self.clear_current_highlights,
            width=95,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray30"),
            text_color=("black", "white")
        )
        self.clear_hl_btn.pack(side="right", padx=8, pady=6)
        
        # 2. Canvas Container with Scrollbars
        self.canvas_frame = ctk.CTkFrame(self, fg_color=("gray85", "gray20"), corner_radius=8)
        self.canvas_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        
        # Standard Tkinter Canvas inside CTkFrame
        self.canvas = tk.Canvas(
            self.canvas_frame,
            bg="#2B2B2B" if ctk.get_appearance_mode() == "Dark" else "#E5E5E5",
            highlightthickness=0,
            cursor="arrow"
        )
        
        self.v_scrollbar = ctk.CTkScrollbar(self.canvas_frame, orientation="vertical", command=self.canvas.yview)
        self.h_scrollbar = ctk.CTkScrollbar(self.canvas_frame, orientation="horizontal", command=self.canvas.xview)
        
        self.canvas.configure(xscrollcommand=self.h_scrollbar.set, yscrollcommand=self.v_scrollbar.set)
        
        self.v_scrollbar.pack(side="right", fill="y")
        self.h_scrollbar.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)

    def _bind_canvas_events(self):
        # Mouse selection
        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        self.canvas.bind("<Motion>", self._on_mouse_hover)
        
        # Scrolling
        self.canvas.bind("<MouseWheel>", self._on_mouse_wheel)
        self.canvas.bind("<Shift-MouseWheel>", self._on_shift_mouse_wheel)
        self.canvas.bind("<Control-MouseWheel>", self._on_ctrl_mouse_wheel)

    def open_file_dialog(self):
        file_path = filedialog.askopenfilename(
            title="Open PDF Document",
            filetypes=[("PDF Files (*.pdf)", "*.pdf"), ("All Files (*.*)", "*.*")]
        )
        if file_path:
            self.load_pdf(file_path)

    def load_pdf(self, file_path: str):
        try:
            self.engine.open_document(file_path)
            self.current_page = 0
            self.page_highlights.clear()
            self._update_page_label()
            self.render_current_page()
            if self.status_callback:
                self.status_callback(f"Opened: {file_path} ({self.engine.page_count} pages)")
        except Exception as e:
            messagebox.showerror("Failed to Open PDF", f"Could not open file:\n{e}")

    def _update_page_label(self):
        if self.engine.is_open():
            self.page_label.configure(text=f"Page {self.current_page + 1} / {self.engine.page_count}")
        else:
            self.page_label.configure(text="Page 0 / 0")

    def render_current_page(self):
        if not self.engine.is_open():
            return
            
        try:
            img, sx, sy = self.engine.render_page(self.current_page, zoom=self.zoom_level)
            self.scale_x = sx
            self.scale_y = sy
            
            self.img_tk = ImageTk.PhotoImage(img)
            
            # Clear canvas
            self.canvas.delete("all")
            
            # Center image on canvas if canvas is larger than image
            canvas_w = self.canvas.winfo_width()
            canvas_h = self.canvas.winfo_height()
            
            offset_x = max((canvas_w - img.width) // 2, 20)
            offset_y = max((canvas_h - img.height) // 2, 20)
            
            self.page_offset_x = offset_x
            self.page_offset_y = offset_y
            self.page_img_width = img.width
            self.page_img_height = img.height
            
            # Draw page image
            self.canvas_image_id = self.canvas.create_image(
                offset_x, offset_y,
                anchor="nw",
                image=self.img_tk
            )
            
            # Set scrollregion with padding
            total_w = offset_x + img.width + 20
            total_h = offset_y + img.height + 20
            self.canvas.configure(scrollregion=(0, 0, total_w, total_h))
            
            # Redraw persistent highlights for this page
            self._draw_saved_highlights()
            
            self._update_page_label()
            self.zoom_label.configure(text=f"{int(self.zoom_level * 100)}%")
        except Exception as e:
            if self.status_callback:
                self.status_callback(f"Render error: {e}")

    def prev_page(self):
        if self.engine.is_open() and self.current_page > 0:
            self.current_page -= 1
            self.render_current_page()

    def next_page(self):
        if self.engine.is_open() and self.current_page < self.engine.page_count - 1:
            self.current_page += 1
            self.render_current_page()

    def _jump_to_page(self, event=None):
        if not self.engine.is_open():
            return
        val = self.jump_entry.get().strip()
        if val.isdigit():
            target = int(val) - 1
            if 0 <= target < self.engine.page_count:
                self.current_page = target
                self.render_current_page()
                self.jump_entry.delete(0, "end")
            else:
                messagebox.showwarning("Page Jump", f"Page must be between 1 and {self.engine.page_count}")

    def zoom_in(self):
        if self.zoom_level < self.max_zoom:
            self.zoom_level = round(min(self.zoom_level + 0.25, self.max_zoom), 2)
            self.render_current_page()

    def zoom_out(self):
        if self.zoom_level > self.min_zoom:
            self.zoom_level = round(max(self.zoom_level - 0.25, self.min_zoom), 2)
            self.render_current_page()

    def fit_to_width(self):
        if not self.engine.is_open():
            return
        canvas_w = self.canvas.winfo_width()
        if canvas_w > 100:
            page_w, _ = self.engine.get_page_size(self.current_page)
            # Available width with margins
            avail_w = canvas_w - 40
            # Since render_page has a 1.5 DPI factor, target zoom:
            target_zoom = avail_w / (page_w * 1.5)
            self.zoom_level = round(max(self.min_zoom, min(target_zoom, self.max_zoom)), 2)
            self.render_current_page()

    def _canvas_to_pdf_coords(self, canvas_x: float, canvas_y: float) -> tuple[float, float]:
        """Translates canvas viewport coordinates to PDF page coordinates in points."""
        actual_x = self.canvas.canvasx(canvas_x) - self.page_offset_x
        actual_y = self.canvas.canvasy(canvas_y) - self.page_offset_y
        pdf_x = actual_x / self.scale_x
        pdf_y = actual_y / self.scale_y
        return (pdf_x, pdf_y)

    def _pdf_to_canvas_coords(self, pdf_x: float, pdf_y: float) -> tuple[float, float]:
        """Translates PDF page coordinates in points to canvas coordinates."""
        cx = pdf_x * self.scale_x + self.page_offset_x
        cy = pdf_y * self.scale_y + self.page_offset_y
        return (cx, cy)

    def _on_mouse_hover(self, event):
        """Updates mouse cursor when hovering over text words."""
        if not self.engine.is_open() or self.is_dragging:
            return
        pdf_x, pdf_y = self._canvas_to_pdf_coords(event.x, event.y)
        word = self.engine.get_word_at_point(self.current_page, pdf_x, pdf_y)
        if word:
            self.canvas.config(cursor="xterm")
        else:
            self.canvas.config(cursor="arrow")

    def _on_mouse_down(self, event):
        """Initiates click or drag selection."""
        if not self.engine.is_open():
            return
        self.drag_start_x = self.canvas.canvasx(event.x)
        self.drag_start_y = self.canvas.canvasy(event.y)
        self.is_dragging = False
        
        if self.drag_rect_id:
            self.canvas.delete(self.drag_rect_id)
            self.drag_rect_id = None

    def _on_mouse_drag(self, event):
        """Draws rubberband selection rectangle during mouse drag."""
        if not self.engine.is_open():
            return
        cur_x = self.canvas.canvasx(event.x)
        cur_y = self.canvas.canvasy(event.y)
        
        dx = abs(cur_x - self.drag_start_x)
        dy = abs(cur_y - self.drag_start_y)
        
        if dx > 5 or dy > 5:
            self.is_dragging = True
            color_name = self.current_highlight_color.get()
            color_hex = self.highlight_colors.get(color_name, "#FFF3BF")
            
            if not self.drag_rect_id:
                self.drag_rect_id = self.canvas.create_rectangle(
                    self.drag_start_x, self.drag_start_y, cur_x, cur_y,
                    outline="#339AF0",
                    fill=color_hex,
                    stipple="gray25",
                    width=2
                )
            else:
                self.canvas.coords(self.drag_rect_id, self.drag_start_x, self.drag_start_y, cur_x, cur_y)

    def _on_mouse_up(self, event):
        """Handles single click (word select) or drag completion (phrase select)."""
        if not self.engine.is_open():
            return
            
        cur_x = self.canvas.canvasx(event.x)
        cur_y = self.canvas.canvasy(event.y)
        
        # Clean up temporary rubberband
        if self.drag_rect_id:
            self.canvas.delete(self.drag_rect_id)
            self.drag_rect_id = None
            
        color_name = self.current_highlight_color.get()
        color_hex = self.highlight_colors.get(color_name, "#FFF3BF")
        
        if not self.is_dragging:
            # Single Click: Select and Highlight Single Word
            pdf_x, pdf_y = self._canvas_to_pdf_coords(event.x, event.y)
            word_tuple = self.engine.get_word_at_point(self.current_page, pdf_x, pdf_y)
            if word_tuple:
                x0, y0, x1, y1, word_text = word_tuple[0], word_tuple[1], word_tuple[2], word_tuple[3], word_tuple[4]
                self._add_highlight(self.current_page, (x0, y0, x1, y1), color_hex)
                if self.on_text_selected:
                    self.on_text_selected(word_text, self.current_page + 1)
        else:
            # Drag Selection: Select and Highlight all words in selection bounding box
            self.is_dragging = False
            p1_x, p1_y = self._canvas_to_pdf_coords(event.x, event.y)
            p0_x, p0_y = self._canvas_to_pdf_coords(
                event.x - (cur_x - self.drag_start_x),
                event.y - (cur_y - self.drag_start_y)
            )
            
            text, matched_rects = self.engine.get_text_in_selection(
                self.current_page, p0_x, p0_y, p1_x, p1_y
            )
            
            if text and matched_rects:
                for rect in matched_rects:
                    self._add_highlight(self.current_page, rect, color_hex)
                if self.on_text_selected:
                    self.on_text_selected(text, self.current_page + 1)

    def _add_highlight(self, page_num: int, rect: tuple, color_hex: str):
        """Records a highlight and draws it onto the canvas."""
        if page_num not in self.page_highlights:
            self.page_highlights[page_num] = []
        self.page_highlights[page_num].append((rect[0], rect[1], rect[2], rect[3], color_hex))
        self._draw_single_highlight(rect, color_hex)

    def _draw_single_highlight(self, rect: tuple, color_hex: str):
        """Draws a highlight rectangle on top of the rendered PDF page on the canvas."""
        x0, y0 = self._pdf_to_canvas_coords(rect[0], rect[1])
        x1, y1 = self._pdf_to_canvas_coords(rect[2], rect[3])
        
        # Translucent stippled rectangle overlay
        self.canvas.create_rectangle(
            x0, y0, x1, y1,
            fill=color_hex,
            stipple="gray50",
            outline="#E67700" if color_hex == "#FFF3BF" else "#495057",
            width=1,
            tags="highlight"
        )

    def _draw_saved_highlights(self):
        """Re-draws all highlights saved for the current page at current zoom level."""
        if self.current_page in self.page_highlights:
            for item in self.page_highlights[self.current_page]:
                rect = (item[0], item[1], item[2], item[3])
                color = item[4]
                self._draw_single_highlight(rect, color)

    def clear_current_highlights(self):
        """Clears highlights on the current page."""
        if self.current_page in self.page_highlights:
            self.page_highlights[self.current_page].clear()
        self.canvas.delete("highlight")
        if self.status_callback:
            self.status_callback(f"Highlights cleared on page {self.current_page + 1}")

    def _on_mouse_wheel(self, event):
        """Handles smooth vertical scrolling."""
        self.canvas.yview_scroll(-1 * (event.delta // 120), "units")

    def _on_shift_mouse_wheel(self, event):
        """Handles horizontal scrolling with Shift key."""
        self.canvas.xview_scroll(-1 * (event.delta // 120), "units")

    def _on_ctrl_mouse_wheel(self, event):
        """Handles zoom with Ctrl + Mouse Wheel."""
        if event.delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()
