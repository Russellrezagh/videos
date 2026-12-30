"""Look: chalk on black, one serif, and a colour for each idea.

Blue is always you (and the futures you win). Red is always the opponent (and the futures
you lose). Gold is always money. Handwriting on paper is always a question for the viewer.
"""
from __future__ import annotations

from manim import DOWN, Text, VGroup
from manimpango import register_font

from .paths import ASSETS

BLACK = "#0D0D0F"
CREAM = "#EADFC8"
DUST = "#9A907F"
FAINT = "#45413A"
SHADE = "#1B1A1A"
BLUE = "#58C4DD"
RED = "#F0635A"
GOLD = "#F7C95C"
GREEN = "#8CC97F"
PURPLE = "#B08FD8"
PAPER = "#F1E7D0"
INK = "#2A2520"
CARD = "#F6F0E2"
CARD_RED = "#CF3B33"
CARD_BLACK = "#1E1E22"
CARD_BACK = "#34424F"

SERIF = "CMU Serif"
HAND = "Kalam"

for _font in sorted((ASSETS / "fonts").glob("*.ttf")):
    register_font(str(_font))


def words(text: str, size: float = 36, color: str = CREAM, font: str = SERIF, **kwargs) -> Text:
    """Text laid out large then scaled, which avoids Pango's small-size kerning drift."""
    base = 144 if len(text) < 30 else 72  # Pango wraps long lines set at large sizes
    return Text(text, font=font, font_size=base, color=color, **kwargs).scale(size / base)


def bold(text: str, size: float = 36, color: str = CREAM, **kwargs) -> Text:
    return words(text, size, color, weight="BOLD", **kwargs)


def italic(text: str, size: float = 36, color: str = CREAM, **kwargs) -> Text:
    return words(text, size, color, slant="ITALIC", **kwargs)


def handwritten(text: str, size: float = 40, color: str = INK, **kwargs) -> Text:
    return words(text, size, color, font=HAND, **kwargs)


def lines(*rows: str, size: float = 36, color: str = CREAM, make=words, buff: float = 0.2, align=None) -> VGroup:
    group = VGroup(*[make(r, size, color) for r in rows])
    return group.arrange(DOWN, buff=buff, **({"aligned_edge": align} if align is not None else {}))
