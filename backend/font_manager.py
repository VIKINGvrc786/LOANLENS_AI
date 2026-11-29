"""Regional font discovery and PDF typography helpers for LoanLens AI."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

import pymupdf

PROJECT_FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"

# Ordered candidates that provide comprehensive Indic + Latin + ₹ coverage.
_FONT_CANDIDATES: tuple[tuple[str, str], ...] = (
    # Project-local bundled fonts (if provided)
    ("Nirmala.ttc", "Nirmala UI"),
    ("NotoSans-Regular.ttf", "Noto Sans"),
    # Windows standard pan-Indic system font
    (r"C:\Windows\Fonts\Nirmala.ttc", "Nirmala UI"),
    # Linux / Debian / Ubuntu Noto font paths
    ("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf", "Noto Sans Devanagari"),
    ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", "Noto Sans"),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "Noto Sans CJK"),
    # macOS pan-Indic fonts
    ("/System/Library/Fonts/Supplemental/Nirmala.ttc", "Nirmala UI"),
    ("/System/Library/Fonts/Kohinoor.ttc", "Kohinoor Devanagari"),
)


def _candidate_paths() -> Iterable[Path]:
    """Yield candidate font file paths in priority order."""
    if PROJECT_FONTS_DIR.is_dir():
        for font_file in sorted(PROJECT_FONTS_DIR.iterdir()):
            if font_file.suffix.lower() in {".ttf", ".ttc", ".otf"}:
                yield font_file
    for raw_path, _ in _FONT_CANDIDATES:
        path = Path(raw_path)
        if not path.is_absolute():
            path = PROJECT_FONTS_DIR / path
        yield path


def find_indic_font_path() -> Path | None:
    """Return the first available pan-Indic font file on this system, if any."""
    env_font = os.environ.get("LOANLENS_PDF_FONT")
    if env_font:
        env_path = Path(env_font)
        if env_path.is_file():
            return env_path

    for candidate in _candidate_paths():
        if candidate.is_file():
            return candidate
    return None


def font_supports_text(font_path: Path, text: str) -> bool:
    """Return True when every non-whitespace character in ``text`` has a glyph."""
    if not text:
        return True
    font = pymupdf.Font(fontfile=str(font_path))
    for ch in text:
        if ch.isspace():
            continue
        if not font.has_glyph(ord(ch)):
            return False
    return True


def build_pdf_font_config() -> tuple[pymupdf.Archive | None, str]:
    """Return ``(archive, font_face_css)`` for ``pymupdf.Story`` PDF rendering."""
    font_path = find_indic_font_path()
    if font_path is None:
        return None, ""

    archive = pymupdf.Archive(str(font_path.parent))
    font_filename = font_path.name
    css = (
        "@font-face {\n"
        '    font-family: "LoanLensIndic";\n'
        f"    src: url({font_filename});\n"
        "}\n"
    )
    return archive, css
