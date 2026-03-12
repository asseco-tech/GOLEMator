"""
Platform-aware font resolution for image-based document generation.

On Windows, Pillow can locate system fonts by bare filename (e.g. "arial.ttf")
because it searches C:\\Windows\\Fonts automatically.  On Linux this does not
work — we need to supply full paths to fonts that are actually installed.

This module provides two resolved font paths:

* ``DEFAULT_FONT``  — a general-purpose Latin font (Arial on Windows,
  DejaVu Sans on Linux, Arial/Helvetica on macOS).
* ``SYMBOL_FONT``   — a font that contains Unicode checkbox / tick glyphs
  such as ✓ (U+2713) and ■ (U+25A0).  On Windows this is Segoe UI Symbol
  (``seguisym.ttf``); on Linux/macOS, DejaVu Sans or Arial covers these
  codepoints.
"""

import os
import sys
import logging

from PIL import ImageFont

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Candidate fonts, in order of preference.
# Each entry is either a bare filename (Pillow will search system dirs on
# Windows) or an absolute path.
# ---------------------------------------------------------------------------

_DEFAULT_FONT_CANDIDATES: list[str] = []
_SYMBOL_FONT_CANDIDATES: list[str] = []

if sys.platform == "win32":
    _DEFAULT_FONT_CANDIDATES = [
        "arial.ttf",
        "calibri.ttf",
        "tahoma.ttf",
    ]
    _SYMBOL_FONT_CANDIDATES = [
        "seguisym.ttf",
        "segoeui.ttf",
        "arial.ttf",
    ]
elif sys.platform == "darwin":
    _DEFAULT_FONT_CANDIDATES = [
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # if installed via Homebrew
    ]
    _SYMBOL_FONT_CANDIDATES = [
        "/Library/Fonts/Arial Unicode.ttf",
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
else:
    # Common Linux font paths
    _DEFAULT_FONT_CANDIDATES = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",  # Arch
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",  # Fedora
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ]
    # DejaVu Sans supports ✓ (U+2713), ■ (U+25A0), X, etc.
    _SYMBOL_FONT_CANDIDATES = list(_DEFAULT_FONT_CANDIDATES)


def _resolve_font(candidates: list[str], purpose: str) -> str:
    """Return the first candidate that Pillow can open, or ``""``."""
    for candidate in candidates:
        try:
            ImageFont.truetype(candidate, 10)
            return candidate
        except (OSError, IOError):
            continue
    logger.warning(
        "No %s font found among candidates: %s. "
        "Text rendering may fail — install DejaVu Sans or provide a "
        "font_path in your config / code.",
        purpose,
        candidates,
    )
    return ""


DEFAULT_FONT: str = _resolve_font(_DEFAULT_FONT_CANDIDATES, "default text")
SYMBOL_FONT: str = _resolve_font(_SYMBOL_FONT_CANDIDATES, "symbol/checkbox")
