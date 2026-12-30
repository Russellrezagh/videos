"""Look: one palette, two typefaces, and a fixed colour for each idea.

Blue always means "my chance of winning" and gold always means "the price".
"""
from __future__ import annotations

import os

import numpy as np
from manim import Text, VGroup, config
from manimpango import register_font
from PIL import Image

from .paths import ASSETS, BUILD

NIGHT = "#081611"
FELT = "#14392D"
PANEL = "#0E2A21"
LINE = "#3C6353"
IVORY = "#F8F2E4"
MUTED = "#A3BBAE"
CHANCE = "#7CC4F5"
PRICE = "#F4B942"
GOOD = "#7FDB8F"
BAD = "#FF6F59"
CARD = "#FBF6EA"
CARD_RED = "#D0342C"
CARD_BLACK = "#1B1F24"
CARD_BACK = "#8E2A2A"

SERIF = "Fraunces"
SANS = "DM Sans"

for _font in sorted((ASSETS / "fonts").glob("*.ttf")):
    register_font(str(_font))


def words(text: str, size: float = 36, color: str = IVORY, font: str = SANS, weight: str = "NORMAL",
          slant: str = "NORMAL", **kwargs) -> Text:
    """Text laid out large then scaled, which avoids Pango's small-size kerning drift."""
    base = 144 if len(text) < 36 else 72  # Pango wraps long lines set at large sizes
    return Text(text, font=font, font_size=base, color=color, weight=weight, slant=slant, **kwargs).scale(size / base)


def serif(text: str, size: float = 60, color: str = IVORY, weight: str = "BOLD", **kwargs) -> Text:
    return words(text, size, color, font=SERIF, weight=weight, **kwargs)


def bold(text: str, size: float = 36, color: str = IVORY, **kwargs) -> Text:
    return words(text, size, color, weight="BOLD", **kwargs)


def lines(*rows: str, size: float = 36, color: str = IVORY, make=words, buff: float = 0.22, align=None, **kw) -> VGroup:
    from manim import DOWN
    group = VGroup(*[make(r, size, color, **kw) for r in rows])
    group.arrange(DOWN, buff=buff, **({"aligned_edge": align} if align is not None else {}))
    return group


def felt_background() -> str:
    """A soft pool of light on a card table, drawn once per resolution."""
    w, h = config.pixel_width, config.pixel_height
    path = BUILD / f"felt_{w}x{h}.png"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((x / w - 0.5) * 1.05) ** 2 + ((y / h - 0.44) * 0.95) ** 2) / 0.62
        glow = np.clip(1 - d, 0, 1)[..., None] ** 1.25
        hexrgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
        img = hexrgb(NIGHT) * (1 - glow) + hexrgb(FELT) * glow
        rng = np.random.default_rng(3)
        img += rng.normal(0, 1.6, (h, w, 1))  # fine grain also prevents banding
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA").save(tmp := path.with_suffix(f".{os.getpid()}.png"))
        os.replace(tmp, path)  # scenes render in parallel
    return str(path)
