import os
import sys
from pathlib import Path

import pytest
from PIL import Image
from pypdf import PdfReader, PdfWriter

# Make the project root importable so `import core` works when running pytest.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import core  # noqa: E402


def make_pdf_with_image(path: Path, size=(2000, 1500)) -> None:
    """Write a single-page PDF embedding one noisy RGB image of `size`.

    Noise (os.urandom) is used on purpose: a flat color compresses to almost
    nothing, which would make size/quality assertions meaningless.
    """
    data = os.urandom(size[0] * size[1] * 3)
    img = Image.frombytes("RGB", size, data)
    img.save(str(path), "PDF", resolution=100.0)


def test_shrink_pdf_preserves_pages_and_writes_valid_pdf(tmp_path):
    src = tmp_path / "in.pdf"
    dst = tmp_path / "out.pdf"
    make_pdf_with_image(src)
    expected_pages = len(PdfReader(str(src)).pages)

    core.shrink_pdf(str(src), str(dst))

    assert dst.exists(), "shrink_pdf should write the destination file"
    assert len(PdfReader(str(dst)).pages) == expected_pages


def test_shrink_pdf_downscales_oversized_image(tmp_path):
    src = tmp_path / "in.pdf"
    dst = tmp_path / "out.pdf"
    make_pdf_with_image(src, size=(2000, 1500))

    core.shrink_pdf(str(src), str(dst), max_px=900)

    out_imgs = PdfReader(str(dst)).pages[0].images
    assert out_imgs, "expected at least one embedded image in output"
    assert max(out_imgs[0].image.size) <= 900


def test_shrink_pdf_reduces_file_size(tmp_path):
    src = tmp_path / "in.pdf"
    dst = tmp_path / "out.pdf"
    make_pdf_with_image(src, size=(2000, 1500))

    report = core.shrink_pdf(str(src), str(dst))

    assert dst.stat().st_size < src.stat().st_size
    assert report.after_bytes < report.before_bytes
    assert report.before_bytes == src.stat().st_size


def _tmp_leftovers(directory: Path):
    return [p.name for p in directory.iterdir() if p.name.endswith(".tmp")]


def test_shrink_pdf_inplace_overwrites_with_smaller_valid_pdf(tmp_path):
    target = tmp_path / "doc.pdf"
    make_pdf_with_image(target, size=(2000, 1500))
    original_size = target.stat().st_size
    original_pages = len(PdfReader(str(target)).pages)

    report = core.shrink_pdf_inplace(str(target))

    assert target.stat().st_size < original_size
    assert len(PdfReader(str(target)).pages) == original_pages
    assert _tmp_leftovers(tmp_path) == [], "no temp file should remain"
    assert report.after_bytes < report.before_bytes


def test_shrink_pdf_inplace_leaves_original_intact_on_failure(tmp_path):
    target = tmp_path / "broken.pdf"
    target.write_bytes(b"not a real pdf, just some bytes " * 10)
    original = target.read_bytes()

    with pytest.raises(Exception):
        core.shrink_pdf_inplace(str(target))

    assert target.read_bytes() == original, "original must be untouched on failure"
    assert _tmp_leftovers(tmp_path) == [], "temp file must be cleaned up on failure"


def test_shrink_pdf_inplace_never_grows_the_file(tmp_path):
    # A PDF with no images: shrinking cannot help, so it must not be replaced
    # with a larger (or equal) file. Original must stay byte-identical.
    target = tmp_path / "vector.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)
    with open(target, "wb") as f:
        writer.write(f)
    original = target.read_bytes()

    report = core.shrink_pdf_inplace(str(target))

    assert target.stat().st_size <= len(original), "must never grow the file"
    if not report.replaced:
        assert target.read_bytes() == original, "untouched when there is no gain"
    assert _tmp_leftovers(tmp_path) == []
