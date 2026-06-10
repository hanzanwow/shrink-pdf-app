# ShrinkPDF — Drag-and-drop Windows app design

**Date:** 2026-06-10
**Status:** Approved
**Origin:** Existing CLI script `C:\Users\natoo\Downloads\shrink_pdf.py` that downscales and
re-encodes embedded PDF images. Goal: let non-technical people use it without installing
Python or typing commands.

## Architecture summary

Two clearly separated layers shipped as a single Windows `.exe`:

1. **Core logic** (`core.py`) — pure, testable PDF-shrinking functions, no UI and no `sys.argv`.
2. **GUI** (`app.py`) — a `tkinterdnd2` window where the user drags one PDF in; it calls the core.

PyInstaller bundles the Python interpreter + all dependencies into one `ShrinkPDF.exe`.

## Locked decisions (from brainstorming)

- **Distribution form:** standalone Windows `.exe`, offline, no Python required.
- **Build approach:** Approach A — real in-window drag-and-drop via `tkinter` + `tkinterdnd2`,
  with a "Choose file" button fallback. (Not the drag-onto-icon variant, not Qt.)
- **Controls:** none. Drag in → compress immediately with fixed defaults `max_px=900`,
  `quality=70`.
- **Output:** overwrite the original file in place, same filename. **No backup kept.**
  Refinement from scrutiny: only overwrite when the result is actually smaller; a PDF that
  gains nothing (vector/text-only, already optimised) is left untouched (`Report.replaced=False`).
- **Batch:** one file at a time.
- **Project location:** `C:\Users\natoo\Downloads\shrink-pdf-app`.

## Components

### `core.py`

Logic lifted from the original script, parameterised instead of reading `argv`.

- `shrink_pdf(src, dst, max_px=900, quality=70) -> Report`
  - Pure: reads `src`, writes a distinct `dst`. Easy to unit-test.
  - Iterates pages/images, downscales any image whose longest side > `max_px` (LANCZOS),
    converts `RGBA/P/LA` → `RGB`, re-encodes via `img.replace(pil, quality=quality)`.
  - Calls `writer.compress_identical_objects(remove_identicals=True, remove_orphans=True)`.
  - Per-image failures are caught and counted, not fatal (same tolerance as the original).
- `shrink_pdf_inplace(path, max_px=900, quality=70) -> Report`
  - Safe overwrite: writes to a temp file in the same directory, then `os.replace(tmp, path)`
    (atomic on Windows, same volume). If shrinking raises, the temp file is removed and the
    original is left untouched.
- `Report` (dataclass): `before_bytes`, `after_bytes`, `saved_image_bytes`, `images_skipped`.
  Provides MB helpers for display.

### `app.py`

- `TkinterDnD.Tk()` root window, fixed small size, Thai UI strings.
- A large drop-zone label: "ลากไฟล์ PDF มาวางที่นี่" plus a "เลือกไฟล์" button (file dialog).
- On drop or selection:
  1. Validate the path ends with `.pdf` (case-insensitive) and exists.
  2. Run `shrink_pdf_inplace` on a **background thread** so the window does not freeze.
  3. Show status "กำลังบีบอัด…" while running.
  4. On success, show "เสร็จ!  {before} MB → {after} MB" (and saved image bytes).
  5. On error, show a friendly `messagebox` and keep the window usable.
- UI updates from the worker thread are marshalled back via `root.after(...)`.

### Packaging — `build.ps1`

```
pyinstaller --onefile --windowed --name ShrinkPDF --collect-all tkinterdnd2 app.py
```

Produces `dist\ShrinkPDF.exe`. `--collect-all tkinterdnd2` ensures the bundled `tkdnd`
native binaries are included (the usual drag-and-drop packaging pitfall).

## Data flow

```
user drags file.pdf  ->  app.py validates  ->  worker thread: core.shrink_pdf_inplace(file.pdf)
                                                       |
                                            temp write -> os.replace -> file.pdf (overwritten)
                                                       |
                                       Report -> root.after -> GUI shows before/after sizes
```

## Error handling

- Dropped item is not a `.pdf` / does not exist → friendly messagebox, no action.
- Corrupt/unreadable PDF (pypdf raises) → messagebox; temp discarded; original intact.
- Individual image that cannot be re-encoded → skipped and counted (mirrors original script).

## Testing strategy (TDD)

`tests/test_core.py` with pytest, targeting the testable core:

- Build a small fixture PDF embedding an oversized image (Pillow → image → pypdf page).
- `shrink_pdf`: output is smaller; page count preserved; output reopens as a valid PDF;
  embedded image's longest side ≤ `max_px`.
- `shrink_pdf_inplace` (happy path): original path now holds the smaller valid PDF; no leftover
  temp file.
- `shrink_pdf_inplace` (failure path): when shrinking raises mid-way, the original bytes are
  unchanged and the temp file is cleaned up.

GUI behaviour and the packaged `.exe` are verified manually (a GUI test harness is not worth
the cost for this scope).

## Out of scope (YAGNI)

- Multiple-file / batch processing.
- User-adjustable quality / resolution controls or presets.
- Keeping backups of originals.
- Cross-platform packaging (macOS/Linux); Windows `.exe` only.
- Re-adding a CLI entry point (the core stays reusable should it be wanted later).
