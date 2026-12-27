"""
PDF Processing Engine for Multilingual PDF Reader & NotePad
Uses PyMuPDF (pymupdf) for fast, accurate rendering and unicode text extraction.
"""

import os
import base64
import pymupdf
from PIL import Image

class PDFEngine:
    def __init__(self):
        self.doc: pymupdf.Document | None = None
        self.file_path: str = ""
        self.page_count: int = 0
        self.cached_words: dict[int, list] = {}  # page_num -> list of word tuples
        
    def open_document(self, file_path: str) -> bool:
        """Opens a PDF file and prepares metadata and caches."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        if self.doc:
            try:
                self.doc.close()
            except Exception:
                pass
            self.cached_words.clear()
            
        self.doc = pymupdf.open(file_path)
        self.file_path = file_path
        self.page_count = len(self.doc)
        return True

    def close(self):
        """Closes the current document."""
        if self.doc:
            try:
                self.doc.close()
            except Exception:
                pass
            self.doc = None
            self.file_path = ""
            self.page_count = 0
            self.cached_words.clear()

    def is_open(self) -> bool:
        return self.doc is not None and not self.doc.is_closed

    def get_page(self, page_num: int) -> pymupdf.Page:
        """Gets a page object (0-indexed)."""
        if not self.is_open():
            raise RuntimeError("No document is open.")
        if page_num < 0 or page_num >= self.page_count:
            raise IndexError(f"Page index {page_num} out of range (0-{self.page_count - 1})")
        return self.doc[page_num]

    def get_page_size(self, page_num: int) -> tuple[float, float]:
        """Returns (width, height) of the page in PDF points."""
        page = self.get_page(page_num)
        rect = page.rect
        return (rect.width, rect.height)

    def render_page(self, page_num: int, zoom: float = 1.0) -> tuple[Image.Image, float, float]:
        """
        Renders a page at the specified zoom level.
        Returns (PIL.Image, scale_x, scale_y).
        """
        page = self.get_page(page_num)
        # Using a DPI multiplier for crisp rendering (96 DPI is 1.33x standard 72 DPI PDF points)
        matrix = pymupdf.Matrix(zoom * 1.5, zoom * 1.5)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        
        # Convert pixmap samples directly to PIL RGB Image
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        
        # Calculate actual scale factor from PDF points to Pixmap pixels
        scale_x = pix.width / page.rect.width
        scale_y = pix.height / page.rect.height
        return (img, scale_x, scale_y)

    def render_page_png_b64(self, page_num: int, dpi_scale: float = 2.0) -> dict:
        """
        Renders a PDF page directly to a base64 PNG data URL using MuPDF's fast C encoder,
        returning dimensions in PDF points alongside pixel dimensions.
        """
        page = self.get_page(page_num)
        matrix = pymupdf.Matrix(dpi_scale, dpi_scale)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        png_bytes = pix.tobytes("png")
        b64_str = base64.b64encode(png_bytes).decode("ascii")
        return {
            "dataUrl": f"data:image/png;base64,{b64_str}",
            "pdfWidth": float(page.rect.width),
            "pdfHeight": float(page.rect.height),
            "pixelWidth": int(pix.width),
            "pixelHeight": int(pix.height),
        }

    def get_words(self, page_num: int) -> list[tuple]:
        """
        Retrieves and caches words with bounding boxes for the given page.
        Returns list of (x0, y0, x1, y1, word_text, block_no, line_no, word_no).
        """
        if page_num in self.cached_words:
            return self.cached_words[page_num]
            
        page = self.get_page(page_num)
        # flags=pymupdf.TEXT_DEHYPHENATE combines hyphenated words across line ends
        words = page.get_text("words", flags=pymupdf.TEXT_DEHYPHENATE)
        self.cached_words[page_num] = words
        return words

    def get_word_at_point(self, page_num: int, x: float, y: float) -> tuple | None:
        """
        Finds a word containing or closest to the given PDF coordinates (x, y).
        Returns (x0, y0, x1, y1, word_text) or None.
        """
        words = self.get_words(page_num)
        
        # 1. Exact hit test
        for w in words:
            x0, y0, x1, y1 = w[0], w[1], w[2], w[3]
            # Add a slight 2-point tolerance for easier clicking
            if (x0 - 2) <= x <= (x1 + 2) and (y0 - 2) <= y <= (y1 + 2):
                return w
                
        # 2. If no exact hit (e.g. CJK script where word tokens might be spaced or narrow),
        # use a 6-point radius search
        closest_word = None
        min_dist = float('inf')
        for w in words:
            x0, y0, x1, y1 = w[0], w[1], w[2], w[3]
            # Distance from point to bounding box
            dx = max(x0 - x, 0, x - x1)
            dy = max(y0 - y, 0, y - y1)
            dist = (dx * dx + dy * dy) ** 0.5
            if dist < 8.0 and dist < min_dist:
                min_dist = dist
                closest_word = w
                
        if closest_word:
            return closest_word
            
        # 3. Fallback for CJK or characters without spaces:
        # Check text in small clip box around click
        page = self.get_page(page_num)
        clip_rect = pymupdf.Rect(x - 5, y - 5, x + 5, y + 5)
        clip_text = page.get_text("text", clip=clip_rect).strip()
        if clip_text:
            return (clip_rect.x0, clip_rect.y0, clip_rect.x1, clip_rect.y1, clip_text, 0, 0, 0)
            
        return None

    def get_text_in_selection(self, page_num: int, x0: float, y0: float, x1: float, y1: float) -> tuple[str, list[tuple]]:
        """
        Extracts all text within a selection rectangle in PDF coordinates.
        Returns (extracted_text, list_of_word_rects).
        Handles all languages and complex scripts.
        """
        sel_rect = pymupdf.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        page = self.get_page(page_num)
        
        # 1. Use page.get_text("text", clip=sel_rect) for direct textual accuracy in any language
        clip_text = page.get_text("text", clip=sel_rect).strip()
        
        # 2. Collect individual word bounding boxes for highlighting
        words = self.get_words(page_num)
        matched_rects = []
        matched_words = []
        for w in words:
            w_rect = pymupdf.Rect(w[0], w[1], w[2], w[3])
            # Check intersection
            intersect = sel_rect.intersect(w_rect)
            if not intersect.is_empty:
                # If at least 25% of the word is within the selection rectangle
                if intersect.get_area() >= 0.25 * w_rect.get_area():
                    matched_rects.append((w[0], w[1], w[2], w[3]))
                    matched_words.append(w)
                    
        # If words matched, use the reading order
        if clip_text:
            final_text = clip_text
        elif matched_words:
            # Sort in reading order
            matched_words.sort(key=lambda item: (item[5], item[6], item[0]))
            final_text = " ".join(item[4] for item in matched_words)
        else:
            final_text = ""
            
        # If no individual words matched but clip_text found (e.g. CJK text),
        # return the selection rectangle itself as the highlight box
        if not matched_rects and final_text:
            matched_rects = [(sel_rect.x0, sel_rect.y0, sel_rect.x1, sel_rect.y1)]
            
        return (final_text, matched_rects)

    def search_text(self, page_num: int, query: str) -> list[pymupdf.Rect]:
        """Searches for a text query on the specified page."""
        if not query or not self.is_open():
            return []
        page = self.get_page(page_num)
        return page.search_for(query)
