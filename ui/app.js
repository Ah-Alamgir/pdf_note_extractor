/* ==========================================================================
   PDF NoteMaster Studio — Spatial Glassmorphism Controller
   ========================================================================== */

const COLOR_HEX = {
  amber: "#FBBF24",
  emerald: "#34D399",
  sky: "#38BDF8",
  rose: "#FB7185",
  violet: "#A78BFA",
};

const AMBIENCE_META = {
  prism: { captionHex: "#110D29", borderHex: "#3B2D70", isDark: true, label: "Prism Aurora" },
  daylight: { captionHex: "#DCEBFF", borderHex: "#93C5FD", isDark: false, label: "Daylight Pearl" },
  emerald: { captionHex: "#061C24", borderHex: "#0F766E", isDark: true, label: "Emerald Borealis" },
  sunset: { captionHex: "#1D0B24", borderHex: "#86198F", isDark: true, label: "Sunset Velvet" },
};

const state = {
  isOpen: false,
  fileName: "",
  pageCount: 0,
  currentPage: 0,
  zoom: 1.0,
  minZoom: 0.5,
  maxZoom: 3.0,
  baseScale: 1.22,
  pdfWidth: 595,
  pdfHeight: 842,
  words: [],
  activeColor: "amber",
  highlights: {},
  searchRects: [],
  clips: [],
  itemCounter: 0,
  thumbsLoadedFor: "",
  ambience: "prism",
};

const el = {};
function bindElements() {
  const ids = [
    "btnToggleThumbs", "brandLogoImg", "brandFallbackSvg", "docFileName",
    "btnOpenPdf", "btnLoadSample", "btnPrevPage", "btnNextPage",
    "inputPageNum", "spanPageTotal", "btnZoomOut", "btnZoomIn",
    "spanZoomPct", "btnFitWidth", "btnClearMarks", "inputSearch",
    "searchCountBadge", "btnClearSearch", "btnOpacityToggle",
    "opacityPopover", "spanOpacityVal", "sliderOpacity", "btnHelp",
    "thumbSidebar", "thumbCountLabel", "thumbList", "pdfPane",
    "emptyState", "btnEmptyOpen", "btnEmptySample", "pdfViewport",
    "pagePedestal", "pdfPageImage", "overlayLayer", "searchLayer",
    "highlightLayer", "hoverWordBox", "dragMarquee", "splitResizer",
    "notesPane", "tabEditor", "tabCards", "clipCountChip",
    "selectFormat", "formatChipsGroup", "btnAddDivider", "chkAutoCapture",
    "viewEditor", "notesTextarea", "viewCards", "clipsEmptyMsg",
    "clipsContainer", "statWords", "statChars", "btnClearNotes",
    "btnCopyAll", "btnSaveNotes", "statusText", "helpModal",
    "btnCloseHelp", "confirmClearModal", "btnCancelClear",
    "btnConfirmClear", "toastContainer"
  ];
  ids.forEach((id) => {
    el[id] = document.getElementById(id);
  });
}

function api() {
  return window.pywebview && window.pywebview.api ? window.pywebview.api : null;
}

function setStatus(msg) {
  if (el.statusText) el.statusText.textContent = msg;
}

function showToast(msg) {
  const toast = document.createElement("div");
  toast.className = "glass-toast";
  toast.innerHTML = `<span class="toast-dot"></span><span></span>`;
  toast.lastElementChild.textContent = msg;
  el.toastContainer.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(-8px)";
    toast.style.transition = "all 0.2s ease";
    setTimeout(() => toast.remove(), 220);
  }, 2100);
}

/* ==========================================================================
   Document & Page Rendering
   ========================================================================== */
function applyDocumentState(docPayload, fitOnLoad = true) {
  if (!docPayload || !docPayload.isOpen) {
    state.isOpen = false;
    el.emptyState.classList.remove("hidden");
    el.pdfViewport.classList.add("hidden");
    el.docFileName.textContent = "PDF NoteMaster Studio";
    el.inputPageNum.value = "0";
    el.spanPageTotal.textContent = "0";
    el.thumbCountLabel.textContent = "0";
    return;
  }

  state.isOpen = true;
  state.fileName = docPayload.fileName || "Document.pdf";
  state.pageCount = docPayload.pageCount || 1;
  state.currentPage = docPayload.pageNum || 0;
  state.highlights = {};
  state.searchRects = [];
  state.thumbsLoadedFor = "";
  el.thumbList.innerHTML = "";

  el.docFileName.textContent = state.fileName;
  el.docFileName.title = docPayload.filePath || state.fileName;
  el.spanPageTotal.textContent = String(state.pageCount);
  el.thumbCountLabel.textContent = String(state.pageCount);

  el.emptyState.classList.add("hidden");
  el.pdfViewport.classList.remove("hidden");

  if (docPayload.pageData) {
    applyPageData(docPayload.pageData);
    if (fitOnLoad) {
      requestAnimationFrame(() => fitToWidth(false));
    }
  }

  if (!el.thumbSidebar.classList.contains("collapsed")) {
    loadThumbnails();
  }
}

function applyPageData(pageData) {
  state.pdfWidth = pageData.pdfWidth || 595;
  state.pdfHeight = pageData.pdfHeight || 842;
  state.words = pageData.words || [];
  el.pdfPageImage.src = pageData.dataUrl;
  el.inputPageNum.value = String(state.currentPage + 1);
  el.hoverWordBox.classList.add("hidden");

  updatePageDimensions();
  renderHighlights();
  renderSearchMatches();
  highlightActiveThumbnail();
}

function updatePageDimensions() {
  if (!state.isOpen) return;
  const cssW = Math.round(state.pdfWidth * state.baseScale * state.zoom);
  // Pedestal has 12px padding on each side (+24px)
  el.pagePedestal.style.width = `${cssW + 24}px`;
  el.spanZoomPct.textContent = `${Math.round(state.zoom * 100)}%`;
}

async function goToPage(targetIndex) {
  if (!state.isOpen || !api()) return;
  const clamped = Math.max(0, Math.min(state.pageCount - 1, targetIndex));
  if (clamped === state.currentPage && el.pdfPageImage.src) return;

  state.currentPage = clamped;
  state.searchRects = [];
  el.searchCountBadge.classList.add("hidden");

  const dpi = Math.min(3.2, Math.max(2.0, state.zoom * 1.85));
  const pageData = await api().get_page_data(state.currentPage, dpi);
  if (pageData && !pageData.error) {
    applyPageData(pageData);
    el.pdfViewport.scrollTop = 0;
    setStatus(`Page ${state.currentPage + 1} of ${state.pageCount} — Click any word or drag across phrases`);
    if (el.inputSearch.value.trim()) {
      runPageSearch();
    }
  }
}

async function setZoom(newZoom, rerenderHiDpi = true) {
  if (!state.isOpen) return;
  const clamped = Math.round(Math.max(state.minZoom, Math.min(state.maxZoom, newZoom)) * 100) / 100;
  state.zoom = clamped;
  updatePageDimensions();

  if (rerenderHiDpi && api() && state.zoom > 1.35) {
    const dpi = Math.min(3.2, state.zoom * 1.8);
    const pageData = await api().get_page_data(state.currentPage, dpi);
    if (pageData && pageData.dataUrl) {
      el.pdfPageImage.src = pageData.dataUrl;
    }
  }
}

function fitToWidth(announce = true) {
  if (!state.isOpen) return;
  const availW = el.pdfViewport.clientWidth - 82;
  if (availW > 140) {
    const targetZoom = availW / (state.pdfWidth * state.baseScale);
    setZoom(targetZoom, false);
    if (announce) setStatus(`Zoom fitted to width (${Math.round(state.zoom * 100)}%)`);
  }
}

/* ==========================================================================
   Thumbnails Drawer
   ========================================================================== */
async function loadThumbnails() {
  if (!state.isOpen || !api()) return;
  if (state.thumbsLoadedFor === state.fileName && el.thumbList.children.length > 0) {
    highlightActiveThumbnail();
    return;
  }
  state.thumbsLoadedFor = state.fileName;
  el.thumbList.innerHTML = "";
  const thumbs = await api().get_thumbnails(60);
  if (!Array.isArray(thumbs)) return;

  thumbs.forEach((t) => {
    const item = document.createElement("div");
    item.className = "thumb-item" + (t.pageNum === state.currentPage ? " active" : "");
    item.dataset.page = String(t.pageNum);
    item.innerHTML = `<img src="${t.dataUrl}" alt="Page ${t.pageNum + 1}" loading="lazy" /><span>Page ${t.pageNum + 1}</span>`;
    item.addEventListener("click", () => goToPage(t.pageNum));
    el.thumbList.appendChild(item);
  });
}

function highlightActiveThumbnail() {
  el.thumbList.querySelectorAll(".thumb-item").forEach((node) => {
    const isMatch = Number(node.dataset.page) === state.currentPage;
    node.classList.toggle("active", isMatch);
    if (isMatch) node.scrollIntoView({ block: "nearest", behavior: "smooth" });
  });
}

/* ==========================================================================
   Coordinate Math & Interactive Glass Overlays
   ========================================================================== */
function clientToPdfCoords(clientX, clientY) {
  const rect = el.overlayLayer.getBoundingClientRect();
  const relX = Math.max(0, Math.min(rect.width, clientX - rect.left));
  const relY = Math.max(0, Math.min(rect.height, clientY - rect.top));
  return {
    pdfX: (relX / rect.width) * state.pdfWidth,
    pdfY: (relY / rect.height) * state.pdfHeight,
    pxX: relX,
    pxY: relY,
  };
}

function pdfRectToPctStyle(x0, y0, x1, y1, padPt = 1.4) {
  const left = ((x0 - padPt) / state.pdfWidth) * 100;
  const top = ((y0 - padPt) / state.pdfHeight) * 100;
  const width = ((x1 - x0 + padPt * 2) / state.pdfWidth) * 100;
  const height = ((y1 - y0 + padPt * 2) / state.pdfHeight) * 100;
  return `left:${left.toFixed(3)}%;top:${top.toFixed(3)}%;width:${width.toFixed(3)}%;height:${height.toFixed(3)}%;`;
}

function findWordAtPoint(pdfX, pdfY) {
  for (let i = 0; i < state.words.length; i++) {
    const w = state.words[i];
    if (pdfX >= w[0] - 2 && pdfX <= w[2] + 2 && pdfY >= w[1] - 2 && pdfY <= w[3] + 2) {
      return w;
    }
  }
  let best = null;
  let minDist = 6.5;
  for (let i = 0; i < state.words.length; i++) {
    const w = state.words[i];
    const dx = Math.max(w[0] - pdfX, 0, pdfX - w[2]);
    const dy = Math.max(w[1] - pdfY, 0, pdfY - w[3]);
    const d = Math.hypot(dx, dy);
    if (d < minDist) {
      minDist = d;
      best = w;
    }
  }
  return best;
}

function addPageHighlight(pageIdx, rect, color) {
  if (!state.highlights[pageIdx]) state.highlights[pageIdx] = [];
  state.highlights[pageIdx].push({
    x0: rect[0],
    y0: rect[1],
    x1: rect[2],
    y1: rect[3],
    color,
  });
}

function renderHighlights() {
  el.highlightLayer.innerHTML = "";
  const list = state.highlights[state.currentPage] || [];
  const frag = document.createDocumentFragment();
  list.forEach((h) => {
    const div = document.createElement("div");
    div.className = `hl-pill hl-${h.color}`;
    div.style.cssText = pdfRectToPctStyle(h.x0, h.y0, h.x1, h.y1, 1.5);
    frag.appendChild(div);
  });
  el.highlightLayer.appendChild(frag);
}

function renderSearchMatches() {
  el.searchLayer.innerHTML = "";
  const frag = document.createDocumentFragment();
  state.searchRects.forEach((r) => {
    const div = document.createElement("div");
    div.className = "search-match-box";
    div.style.cssText = pdfRectToPctStyle(r[0], r[1], r[2], r[3], 1.8);
    frag.appendChild(div);
  });
  el.searchLayer.appendChild(frag);
}

let dragInfo = null;

function setupOverlayInteractions() {
  el.overlayLayer.addEventListener("mousemove", (e) => {
    if (!state.isOpen) return;

    if (dragInfo) {
      const cur = clientToPdfCoords(e.clientX, e.clientY);
      const dx = Math.abs(cur.pxX - dragInfo.startPxX);
      const dy = Math.abs(cur.pxY - dragInfo.startPxY);
      if (dx > 5 || dy > 5) {
        dragInfo.isDragging = true;
        el.hoverWordBox.classList.add("hidden");
        el.dragMarquee.classList.remove("hidden");
        el.dragMarquee.style.left = `${Math.min(dragInfo.startPxX, cur.pxX)}px`;
        el.dragMarquee.style.top = `${Math.min(dragInfo.startPxY, cur.pxY)}px`;
        el.dragMarquee.style.width = `${dx}px`;
        el.dragMarquee.style.height = `${dy}px`;
      }
      return;
    }

    const { pdfX, pdfY } = clientToPdfCoords(e.clientX, e.clientY);
    const word = findWordAtPoint(pdfX, pdfY);
    if (word) {
      el.overlayLayer.classList.add("word-hover");
      el.hoverWordBox.style.cssText = pdfRectToPctStyle(word[0], word[1], word[2], word[3], 1.8);
      el.hoverWordBox.classList.remove("hidden");
    } else {
      el.overlayLayer.classList.remove("word-hover");
      el.hoverWordBox.classList.add("hidden");
    }
  });

  el.overlayLayer.addEventListener("mouseleave", () => {
    el.hoverWordBox.classList.add("hidden");
    el.overlayLayer.classList.remove("word-hover");
  });

  el.overlayLayer.addEventListener("mousedown", (e) => {
    if (!state.isOpen || e.button !== 0) return;
    const pt = clientToPdfCoords(e.clientX, e.clientY);
    dragInfo = {
      startPdfX: pt.pdfX,
      startPdfY: pt.pdfY,
      startPxX: pt.pxX,
      startPxY: pt.pxY,
      isDragging: false,
    };
  });

  window.addEventListener("mouseup", async (e) => {
    if (!dragInfo || !state.isOpen) return;
    const info = dragInfo;
    dragInfo = null;
    el.dragMarquee.classList.add("hidden");

    const endPt = clientToPdfCoords(e.clientX, e.clientY);

    if (!info.isDragging) {
      let word = findWordAtPoint(endPt.pdfX, endPt.pdfY);
      if (!word && api()) {
        word = await api().get_word_at(state.currentPage, endPt.pdfX, endPt.pdfY);
      }
      if (word && word[4]) {
        addPageHighlight(state.currentPage, [word[0], word[1], word[2], word[3]], state.activeColor);
        renderHighlights();
        handleExtractedText(word[4], state.currentPage + 1);
      }
    } else if (api()) {
      const res = await api().extract_selection(
        state.currentPage,
        info.startPdfX,
        info.startPdfY,
        endPt.pdfX,
        endPt.pdfY
      );
      if (res && res.text) {
        (res.rects || []).forEach((r) => addPageHighlight(state.currentPage, r, state.activeColor));
        renderHighlights();
        handleExtractedText(res.text, state.currentPage + 1);
      }
    }
  });
}

/* ==========================================================================
   Note Studio & Cards
   ========================================================================== */
function handleExtractedText(rawText, pageNumber) {
  const cleaned = (rawText || "").trim().replace(/\u00a0/g, " ");
  if (!cleaned) return;

  if (!el.chkAutoCapture.checked) {
    setStatus(`Selected "${cleaned.slice(0, 34)}" (Auto-capture paused)`);
    return;
  }

  state.itemCounter += 1;
  const fmt = el.selectFormat.value;
  const existing = el.notesTextarea.value.trim();

  let piece = "";
  if (fmt === "line") {
    piece = existing ? `\n${cleaned}\n` : `${cleaned}\n`;
  } else if (fmt === "bullet") {
    piece = existing ? `\n• ${cleaned}\n` : `• ${cleaned}\n`;
  } else if (fmt === "numbered") {
    piece = existing ? `\n${state.itemCounter}. ${cleaned}\n` : `${state.itemCounter}. ${cleaned}\n`;
  } else if (fmt === "citation") {
    piece = existing ? `\n[Page ${pageNumber}] ${cleaned}\n` : `[Page ${pageNumber}] ${cleaned}\n`;
  } else if (fmt === "comma") {
    piece = existing ? `, ${cleaned}` : `${cleaned}`;
  } else {
    piece = existing ? ` ${cleaned}` : `${cleaned}`;
  }

  el.notesTextarea.value += piece;
  el.notesTextarea.scrollTop = el.notesTextarea.scrollHeight;

  state.clips.push({
    id: Date.now() + Math.random(),
    text: cleaned,
    page: pageNumber,
    color: state.activeColor,
  });

  renderClipsList();
  updateNoteStats();

  const preview = cleaned.length > 32 ? cleaned.slice(0, 29) + "..." : cleaned;
  setStatus(`Captured "${preview}" from Page ${pageNumber}`);
}

function renderClipsList() {
  el.clipCountChip.textContent = String(state.clips.length);
  el.clipsEmptyMsg.classList.toggle("hidden", state.clips.length > 0);
  el.clipsContainer.innerHTML = "";

  state.clips.forEach((clip) => {
    const card = document.createElement("div");
    card.className = "clip-card";
    card.style.setProperty("--clip-accent", COLOR_HEX[clip.color] || "#38BDF8");

    const textDiv = document.createElement("div");
    textDiv.className = "clip-text";
    textDiv.textContent = clip.text;

    const meta = document.createElement("div");
    meta.className = "clip-meta";

    const pageBtn = document.createElement("button");
    pageBtn.className = "clip-page-btn";
    pageBtn.textContent = `Page ${clip.page}`;
    pageBtn.title = `Jump to Page ${clip.page}`;
    pageBtn.addEventListener("click", () => goToPage(clip.page - 1));

    const actions = document.createElement("div");
    actions.className = "clip-card-actions";

    const copyBtn = document.createElement("button");
    copyBtn.className = "clip-icon-btn";
    copyBtn.title = "Copy Clip";
    copyBtn.innerHTML = `<svg viewBox="0 0 24 24"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>`;
    copyBtn.addEventListener("click", () => copyString(clip.text, "Clip copied"));

    const delBtn = document.createElement("button");
    delBtn.className = "clip-icon-btn del";
    delBtn.title = "Remove Clip";
    delBtn.innerHTML = `<svg viewBox="0 0 24 24"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`;
    delBtn.addEventListener("click", () => {
      state.clips = state.clips.filter((c) => c.id !== clip.id);
      renderClipsList();
    });

    actions.append(copyBtn, delBtn);
    meta.append(pageBtn, actions);
    card.append(textDiv, meta);
    el.clipsContainer.appendChild(card);
  });
}

function updateNoteStats() {
  const txt = el.notesTextarea.value.trim();
  const chars = txt.length;
  const words = txt ? txt.split(/\s+/).length : 0;
  el.statWords.textContent = `${words} word${words !== 1 ? "s" : ""}`;
  el.statChars.textContent = `${chars} char${chars !== 1 ? "s" : ""}`;
}

async function copyString(content, toastMessage = "Copied all notes to clipboard") {
  if (!content) {
    showToast("Note Studio is empty");
    return;
  }
  try {
    await navigator.clipboard.writeText(content);
  } catch {
    if (api()) await api().copy_to_clipboard(content);
  }
  showToast(toastMessage);
}

/* ==========================================================================
   Search, Ambience Themes, Resizer & Controls
   ========================================================================== */
async function runPageSearch() {
  const q = el.inputSearch.value.trim();
  el.btnClearSearch.classList.toggle("hidden", q.length === 0);
  if (!state.isOpen || !q || !api()) {
    state.searchRects = [];
    el.searchCountBadge.classList.add("hidden");
    renderSearchMatches();
    return;
  }
  const rects = await api().search_page(state.currentPage, q);
  state.searchRects = Array.isArray(rects) ? rects : [];
  el.searchCountBadge.textContent = String(state.searchRects.length);
  el.searchCountBadge.classList.remove("hidden");
  renderSearchMatches();
  setStatus(`Found ${state.searchRects.length} match${state.searchRects.length !== 1 ? "es" : ""} for "${q}"`);
}

function applyAmbienceTheme(themeId) {
  const meta = AMBIENCE_META[themeId] || AMBIENCE_META.prism;
  state.ambience = themeId;
  document.documentElement.setAttribute("data-ambience", themeId);
  document.querySelectorAll(".ambience-orb").forEach((b) => {
    b.classList.toggle("active", b.dataset.themeId === themeId);
  });
  if (api()) {
    api().set_window_ambience(meta.isDark, meta.captionHex, meta.borderHex);
  }
  showToast(`Theme: ${meta.label}`);
}

function setupSplitResizer() {
  let active = false;
  el.splitResizer.addEventListener("mousedown", (e) => {
    e.preventDefault();
    active = true;
    el.splitResizer.classList.add("dragging");
    document.body.style.cursor = "col-resize";
  });

  window.addEventListener("mousemove", (e) => {
    if (!active) return;
    const totalW = window.innerWidth - 28;
    const rightWidth = window.innerWidth - e.clientX - 14;
    const pct = Math.max(26, Math.min(52, (rightWidth / totalW) * 100));
    el.notesPane.style.width = `${pct.toFixed(2)}%`;
  });

  window.addEventListener("mouseup", () => {
    if (!active) return;
    active = false;
    el.splitResizer.classList.remove("dragging");
    document.body.style.cursor = "";
  });
}

function wireControls() {
  const doOpen = async () => {
    if (!api()) return;
    const res = await api().open_pdf_dialog();
    if (res && res.isOpen) {
      applyDocumentState(res, true);
      showToast(`Opened ${res.fileName}`);
      setStatus(`${res.pageCount} page${res.pageCount !== 1 ? "s" : ""} — Click any word or drag across phrases to capture`);
    }
  };
  const doSample = async () => {
    if (!api()) return;
    const res = await api().load_sample_pdf();
    if (res && res.isOpen) {
      applyDocumentState(res, true);
      showToast("Loaded Multilingual Sample PDF");
      setStatus("Sample loaded — Click any word or drag across phrases to capture!");
    } else if (res && res.error) {
      showToast(res.error);
    }
  };

  el.btnOpenPdf.addEventListener("click", doOpen);
  el.btnEmptyOpen.addEventListener("click", doOpen);
  el.btnLoadSample.addEventListener("click", doSample);
  el.btnEmptySample.addEventListener("click", doSample);

  // Thumbnails Drawer
  el.btnToggleThumbs.addEventListener("click", () => {
    const collapsed = el.thumbSidebar.classList.toggle("collapsed");
    el.btnToggleThumbs.classList.toggle("active", !collapsed);
    if (!collapsed) loadThumbnails();
  });

  // Ambience Orbs
  document.querySelectorAll(".ambience-orb").forEach((orb) => {
    orb.addEventListener("click", () => applyAmbienceTheme(orb.dataset.themeId));
  });

  // Format Chips
  document.querySelectorAll(".fmt-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".fmt-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      el.selectFormat.value = chip.dataset.fmt || "line";
    });
  });

  // Page Nav
  el.btnPrevPage.addEventListener("click", () => goToPage(state.currentPage - 1));
  el.btnNextPage.addEventListener("click", () => goToPage(state.currentPage + 1));
  el.inputPageNum.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      const val = parseInt(el.inputPageNum.value.trim(), 10);
      if (!Number.isNaN(val) && val >= 1 && val <= state.pageCount) {
        goToPage(val - 1);
      } else {
        el.inputPageNum.value = String(state.currentPage + 1);
      }
      el.inputPageNum.blur();
    }
  });

  // Zoom
  el.btnZoomIn.addEventListener("click", () => setZoom(state.zoom + 0.2));
  el.btnZoomOut.addEventListener("click", () => setZoom(state.zoom - 0.2));
  el.spanZoomPct.addEventListener("click", () => setZoom(1.0));
  el.btnFitWidth.addEventListener("click", () => fitToWidth(true));

  el.pdfViewport.addEventListener(
    "wheel",
    (e) => {
      if (e.ctrlKey) {
        e.preventDefault();
        setZoom(state.zoom + (e.deltaY < 0 ? 0.15 : -0.15));
      }
    },
    { passive: false }
  );

  // Swatch Colors
  document.querySelectorAll(".swatch-dot").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".swatch-dot").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.activeColor = btn.dataset.color || "amber";
    });
  });

  // Clear Page Highlights
  el.btnClearMarks.addEventListener("click", () => {
    if (!state.isOpen) return;
    state.highlights[state.currentPage] = [];
    renderHighlights();
    showToast(`Cleared marks on Page ${state.currentPage + 1}`);
  });

  // Search
  let searchTimer = null;
  el.inputSearch.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(runPageSearch, 150);
  });
  el.inputSearch.addEventListener("keydown", (e) => {
    if (e.key === "Enter") runPageSearch();
    if (e.key === "Escape") {
      el.inputSearch.value = "";
      runPageSearch();
      el.inputSearch.blur();
    }
  });
  el.btnClearSearch.addEventListener("click", () => {
    el.inputSearch.value = "";
    runPageSearch();
  });

  // Optional Window Opacity Popover (Defaults to crisp 100% — no ghosting!)
  el.btnOpacityToggle.addEventListener("click", (e) => {
    e.stopPropagation();
    el.opacityPopover.classList.toggle("hidden");
  });
  document.addEventListener("click", (e) => {
    if (!el.opacityPopover.contains(e.target) && e.target !== el.btnOpacityToggle) {
      el.opacityPopover.classList.add("hidden");
    }
  });
  el.sliderOpacity.addEventListener("input", () => {
    const pct = Number(el.sliderOpacity.value);
    el.spanOpacityVal.textContent = `${pct}%`;
    if (api()) api().set_window_opacity(pct / 100);
  });

  // Note Studio Tabs
  const switchTab = (mode) => {
    const isEditor = mode === "editor";
    el.tabEditor.classList.toggle("active", isEditor);
    el.tabCards.classList.toggle("active", !isEditor);
    el.viewEditor.classList.toggle("hidden", !isEditor);
    el.viewCards.classList.toggle("hidden", isEditor);
  };
  el.tabEditor.addEventListener("click", () => switchTab("editor"));
  el.tabCards.addEventListener("click", () => switchTab("cards"));

  // Note Actions
  el.notesTextarea.addEventListener("input", updateNoteStats);

  el.btnAddDivider.addEventListener("click", () => {
    const prefix = el.notesTextarea.value.trim() ? "\n\n" : "";
    el.notesTextarea.value += `${prefix}──────────────────────────────\n\n`;
    el.notesTextarea.scrollTop = el.notesTextarea.scrollHeight;
    updateNoteStats();
  });

  el.btnCopyAll.addEventListener("click", () => {
    copyString(el.notesTextarea.value.trim(), "All notes copied to clipboard");
  });

  el.btnSaveNotes.addEventListener("click", async () => {
    const content = el.notesTextarea.value.trim();
    if (!content) {
      showToast("Note Studio is empty");
      return;
    }
    if (!api()) return;
    const res = await api().save_notes_dialog(content);
    if (res && res.saved) {
      showToast("Notes exported (UTF-8)");
      setStatus(`Exported notes to ${res.path}`);
    } else if (res && res.error) {
      showToast(`Export failed: ${res.error}`);
    }
  });

  // Clear Modal
  el.btnClearNotes.addEventListener("click", () => {
    if (!el.notesTextarea.value.trim() && state.clips.length === 0) return;
    el.confirmClearModal.classList.remove("hidden");
  });
  el.btnCancelClear.addEventListener("click", () => el.confirmClearModal.classList.add("hidden"));
  el.btnConfirmClear.addEventListener("click", () => {
    el.notesTextarea.value = "";
    state.clips = [];
    state.itemCounter = 0;
    renderClipsList();
    updateNoteStats();
    el.confirmClearModal.classList.add("hidden");
    showToast("Note Studio cleared");
  });

  // Help Modal
  el.btnHelp.addEventListener("click", () => el.helpModal.classList.remove("hidden"));
  el.btnCloseHelp.addEventListener("click", () => el.helpModal.classList.add("hidden"));
  [el.helpModal, el.confirmClearModal].forEach((backdrop) => {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) backdrop.classList.add("hidden");
    });
  });

  // Keyboard Shortcuts
  window.addEventListener("keydown", (e) => {
    const tag = document.activeElement ? document.activeElement.tagName : "";
    const inInput = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";

    if (e.ctrlKey && e.key.toLowerCase() === "o") {
      e.preventDefault();
      doOpen();
    } else if (e.ctrlKey && e.key.toLowerCase() === "s") {
      e.preventDefault();
      el.btnSaveNotes.click();
    } else if (e.ctrlKey && e.key.toLowerCase() === "f") {
      e.preventDefault();
      el.inputSearch.focus();
      el.inputSearch.select();
    } else if (e.key === "F1") {
      e.preventDefault();
      el.helpModal.classList.toggle("hidden");
    } else if (e.key === "Escape") {
      el.helpModal.classList.add("hidden");
      el.confirmClearModal.classList.add("hidden");
      el.opacityPopover.classList.add("hidden");
    } else if (!inInput && e.key === "ArrowLeft") {
      e.preventDefault();
      goToPage(state.currentPage - 1);
    } else if (!inInput && e.key === "ArrowRight") {
      e.preventDefault();
      goToPage(state.currentPage + 1);
    }
  });
}

let booted = false;
async function bootApp() {
  if (booted || !api()) return;
  booted = true;

  try {
    const init = await api().get_initial_state();
    if (init && init.logoDataUrl) {
      el.brandLogoImg.src = init.logoDataUrl;
      el.brandLogoImg.style.display = "block";
      el.brandFallbackSvg.style.display = "none";
    }
    if (init && init.doc && init.doc.isOpen) {
      applyDocumentState(init.doc, true);
      setStatus(`${init.doc.pageCount} page${init.doc.pageCount !== 1 ? "s" : ""} — Click any word or drag across text to extract`);
    }
  } catch (err) {
    console.error("Boot failed:", err);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  bindElements();
  setupOverlayInteractions();
  setupSplitResizer();
  wireControls();
  if (api()) bootApp();
});

window.addEventListener("pywebviewready", bootApp);
