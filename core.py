"""Core PDF-shrinking logic, free of any UI or argv handling.

Lifted from the original shrink_pdf.py script and parameterised so it can be
called from a GUI, a CLI, or tests. Downscales and re-encodes embedded images
to make a PDF smaller.
"""

import os
from dataclasses import dataclass

from pypdf import PdfReader, PdfWriter
from PIL import Image

DEFAULT_MAX_PX = 900
DEFAULT_QUALITY = 70


@dataclass
class Report:
    """Outcome of a shrink operation."""

    before_bytes: int
    after_bytes: int
    saved_image_bytes: int
    images_skipped: int
    replaced: bool = True  # for in-place: was the original actually overwritten?

    @property
    def before_mb(self) -> float:
        return self.before_bytes / 1e6

    @property
    def after_mb(self) -> float:
        return self.after_bytes / 1e6


def shrink_pdf(src: str, dst: str, max_px: int = DEFAULT_MAX_PX,
               quality: int = DEFAULT_QUALITY) -> Report:
    """Read `src`, shrink its embedded images, write the result to `dst`.

    `src` and `dst` must be different paths; use shrink_pdf_inplace to overwrite
    a file safely.
    """
    reader = PdfReader(src)
    writer = PdfWriter()
    writer.append(reader)

    saved = 0
    skipped = 0
    for page in writer.pages:
        for img in page.images:
            try:
                before = len(img.indirect_reference.get_object()._data)
                pil = img.image
                if pil is None:
                    continue
                if max(pil.size) > max_px:
                    pil.thumbnail((max_px, max_px), Image.LANCZOS)
                if pil.mode in ("RGBA", "P", "LA"):
                    pil = pil.convert("RGB")
                img.replace(pil, quality=quality)
                after = len(img.indirect_reference.get_object()._data)
                saved += max(0, before - after)
            except Exception:
                skipped += 1

    # Strip dead weight left behind by the replacements.
    writer.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)

    with open(dst, "wb") as f:
        writer.write(f)

    return Report(
        before_bytes=os.path.getsize(src),
        after_bytes=os.path.getsize(dst),
        saved_image_bytes=saved,
        images_skipped=skipped,
    )


def shrink_pdf_inplace(path: str, max_px: int = DEFAULT_MAX_PX,
                       quality: int = DEFAULT_QUALITY) -> Report:
    """Shrink `path` and overwrite it with the result.

    Writes to a temp file in the same directory first, then atomically swaps it
    into place with os.replace. If anything goes wrong, the temp file is removed
    and the original is left untouched.
    """
    directory = os.path.dirname(os.path.abspath(path))
    tmp = os.path.join(directory, f".{os.path.basename(path)}.shrink.tmp")
    try:
        report = shrink_pdf(path, tmp, max_px=max_px, quality=quality)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise

    if report.after_bytes < report.before_bytes:
        os.replace(tmp, path)
    else:
        # Shrinking gave no gain (e.g. a vector/text-only or already-optimised
        # PDF). Don't destroy the original for nothing — keep it as-is.
        os.remove(tmp)
        report.replaced = False
        report.after_bytes = report.before_bytes
    return report
