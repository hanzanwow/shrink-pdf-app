import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import parse_dropped_path  # noqa: E402


def test_parse_plain_path():
    assert parse_dropped_path("C:/docs/file.pdf") == "C:/docs/file.pdf"


def test_parse_braced_path_with_spaces():
    assert parse_dropped_path("{C:/docs/my report.pdf}") == "C:/docs/my report.pdf"


def test_parse_takes_first_of_multiple():
    assert parse_dropped_path("C:/a.pdf C:/b.pdf") == "C:/a.pdf"


def test_parse_first_of_multiple_braced():
    assert parse_dropped_path("{C:/a b.pdf} {C:/c d.pdf}") == "C:/a b.pdf"


def test_parse_empty_returns_empty():
    assert parse_dropped_path("   ") == ""
