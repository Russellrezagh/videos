"""Things on the table. Each one draws a domain object and nothing else."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arc, CurvedArrow, Ellipse, Line, Polygon, Rectangle, RoundedRectangle, SVGMobject, VGroup,
    VMobject,
)

from domain.cards import Card, Suit
from domain.cards import cards as parse_cards

from .cast import Player
from .paths import BUILD
from .theme import (
    BLACK, BLUE, CARD, CARD_BACK, CARD_BLACK, CARD_RED, CREAM, DUST, FAINT, GOLD, GREEN, INK, PAPER, PURPLE, RED,
    bold, handwritten, italic, words,
)

SUIT_PATHS = {
    Suit.HEARTS: '<path d="M50 90 C22 64 6 47 6 29 C6 13 18 5 30 5 C39 5 46 10 50 19 C54 10 61 5 70 5 C82 5 94 13 94 29 C94 47 78 64 50 90 Z"/>',
    Suit.DIAMONDS: '<path d="M50 3 C58 20 70 36 85 50 C70 64 58 80 50 97 C42 80 30 64 15 50 C30 36 42 20 50 3 Z"/>',
    Suit.SPADES: '<path d="M50 4 C57 23 94 42 94 65 C94 78 84 85 74 85 C66 85 58 81 54 73 C55 84 59 92 66 97 L34 97 C41 92 45 84 46 73 C42 81 34 85 26 85 C16 85 6 78 6 65 C6 42 43 23 50 4 Z"/>',
    Suit.CLUBS: '<path d="M50 4 C62 4 71 13 71 25 C71 32 68 38 63 43 C66 41 70 40 74 40 C86 40 95 49 95 61 C95 73 86 82 74 82 C65 82 57 77 53 69 C54 82 58 91 66 97 L34 97 C42 91 46 82 47 69 C43 77 35 82 26 82 C14 82 5 73 5 61 C5 49 14 40 26 40 C30 40 34 41 37 43 C32 38 29 32 29 25 C29 13 38 4 50 4 Z"/>',
}


@lru_cache(maxsize=None)
def _suit_template(suit: Suit) -> VMobject:
    path = BUILD / f"suit_{suit.name.lower()}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">{SUIT_PATHS[suit]}</svg>')
    return SVGMobject(str(path), stroke_width=0)[0]


def suit_shape(suit: Suit, height: float = 0.5, color: str | None = None) -> VMobject:
    color = color or (CARD_RED if suit.is_red else CARD_BLACK)
    return _suit_template(suit).copy().set_fill(color, 1).set_stroke(width=0).scale_to_fit_height(height)


@lru_cache(maxsize=None)
def _rank_template(label: str) -> VMobject:
    return bold(label, 60, CARD_BLACK)


# --------------------------------------------------------------------------- #
# Cards
# --------------------------------------------------------------------------- #

class CardMob(VGroup):
    """A playing card, 1.0 x 1.4 before scaling. `None` is face down."""

    W, H = 1.0, 1.4

    def __init__(self, card: Card | str | None = None, height: float = 1.4):
        super().__init__()
        self.card = parse_cards(card)[0] if isinstance(card, str) else card
        w, h = self.W, self.H
        self.base = RoundedRectangle(width=w, height=h, corner_radius=0.09, stroke_width=0, fill_opacity=1,
                                     fill_color=CARD if self.card else "#D9CDB4")
        self.add(self.base)
        if self.card is None:
            self.add(RoundedRectangle(width=w - 0.1, height=h - 0.1, corner_radius=0.06, stroke_width=0,
                                      fill_color=CARD_BACK, fill_opacity=1))
            for r in range(5):
                for c in range(3):
                    p = np.array([(c - 1) * 0.25, (r - 2) * 0.24, 0])
                    self.add(Polygon(p + 0.1 * UP, p + 0.1 * RIGHT, p + 0.1 * DOWN, p + 0.1 * LEFT, stroke_width=0,
                                     fill_color="#5C7284", fill_opacity=0.8))
        else:
            color = CARD_RED if self.card.suit.is_red else CARD_BLACK
            rank = _rank_template(self.card.rank.label).copy().set_color(color).scale_to_fit_height(0.32)
            if rank.width > 0.42:
                rank.stretch_to_fit_width(0.42)
            rank.move_to([-w / 2 + 0.27, h / 2 - 0.28, 0])
            self.add(rank, suit_shape(self.card.suit, 0.2).next_to(rank, DOWN, buff=0.07),
                     suit_shape(self.card.suit, 0.54).move_to([0.13, -0.27, 0]))
        self.scale(height / h)


def card_row(text: str, height: float = 1.4, buff: float = 0.14) -> VGroup:
    """'Kh 9h ??' -> a row of cards; '??' is face down."""
    return VGroup(*[CardMob(None if t == "??" else t, height) for t in text.split()]).arrange(RIGHT, buff=buff)


def mini_card(card: Card, height: float = 0.62) -> VGroup:
    """Small, cheap card for showing many at once."""
    color = CARD_RED if card.suit.is_red else CARD_BLACK
    base = RoundedRectangle(width=height * 0.74, height=height, corner_radius=height * 0.1, stroke_width=0,
                            fill_color=CARD, fill_opacity=1)
    rank = _rank_template(card.rank.label).copy().set_color(color).scale_to_fit_height(height * 0.33)
    return VGroup(base, rank.move_to(base.get_center() + UP * height * 0.2),
                  suit_shape(card.suit, height * 0.32).move_to(base.get_center() + DOWN * height * 0.2))


# --------------------------------------------------------------------------- #
# Money
# --------------------------------------------------------------------------- #
CHIP = {"Blue": "#3F9FBE", "Red": "#CE4B43", "Green": "#6DA861", "Purple": "#8E6CBC", "Pot": "#D9A93C"}
CHIP_VALUE = 5  # every chip is worth 5, so a stack's height is honest


def chip(owner: str = "Pot", width: float = 0.5) -> VGroup:
    h = width * 0.2
    body = RoundedRectangle(width=width, height=h, corner_radius=h * 0.42, stroke_color=BLACK, stroke_width=1,
                            fill_color=CHIP[owner], fill_opacity=1)
    marks = [Rectangle(width=width * 0.12, height=h * 0.9, stroke_width=0, fill_color=CREAM, fill_opacity=0.85)
             .shift(x * width * RIGHT) for x in (-0.25, 0.25)]
    return VGroup(body, *marks)


def chips(amount: float, owner: str = "Pot", width: float = 0.5, per_stack: int = 5) -> VGroup:
    """Side view of `amount` in stacks of chips. A flat group of chips, so they can fly one by one."""
    count = int(round(amount / CHIP_VALUE))
    stacks = -(-count // per_stack)
    out = VGroup()
    for i in range(count):
        s, level = divmod(i, per_stack)
        out.add(chip(owner, width).move_to([(s - (stacks - 1) / 2) * width * 1.12, level * width * 0.185, 0]))
    return out


def block(size: float = 0.9, color: str = GOLD, opacity: float = 0.95) -> RoundedRectangle:
    """A slab of money: the unit the big decisions are measured in."""
    return RoundedRectangle(width=size, height=size, corner_radius=0.06, stroke_color=BLACK, stroke_width=3,
                            fill_color=color, fill_opacity=opacity)


# --------------------------------------------------------------------------- #
# The table
# --------------------------------------------------------------------------- #

class Table(VGroup):
    """Four seats. Blue, the viewer, is always at the bottom."""

    SEATS = {"Red": (-4.5, 2.0), "Green": (0.0, 2.75), "Purple": (4.5, 2.0), "Blue": (-2.6, -2.85)}
    CARDS = {"Red": (-3.35, 0.95), "Green": (0.0, 1.35), "Purple": (3.35, 0.95), "Blue": (0.0, -2.75)}
    BETS = {"Red": (-3.35, -0.05), "Green": (1.35, 1.25), "Purple": (3.35, -0.05), "Blue": (0.0, -1.3)}
    POT = np.array([3.3, -1.2, 0.0])
    CENTRE = np.array([0.0, -0.1, 0.0])

    def __init__(self, seats=("Red", "Green", "Purple", "Blue"), height: float = 1.55):
        super().__init__()
        at = lambda xy: np.array([*xy, 0.0])
        self.players = {name: Player(name, height=height, look=self._inward(name)).move_to(at(self.SEATS[name])) for name in seats}
        self.felt = Ellipse(width=11.2, height=4.9, stroke_color="#6B5A45", stroke_width=10, fill_color="#14231E",
                            fill_opacity=1).move_to([0, -0.35, 0])
        for name in seats:
            if name != "Blue":
                self.add(self.players[name].set_z_index(-2))  # they sit behind the table
        self.add(self.felt)
        if "Blue" in seats:
            self.add(self.players["Blue"])

    def _inward(self, name: str) -> tuple[float, float]:
        d = self.CENTRE[:2] - np.array(self.SEATS[name])
        return tuple(d / np.linalg.norm(d))

    def __getattr__(self, name):
        if name in ("red", "green", "purple", "blue"):
            return self.players[name.capitalize()]
        return super().__getattr__(name)

    def cards_at(self, who: str, cards: str = "?? ??", height: float | None = None) -> VGroup:
        big = who == "Blue"
        row = card_row(cards, height or (1.5 if big else 0.82), 0.12 if big else 0.07)
        return row.move_to([*self.CARDS[who], 0])

    def bet_at(self, who: str, amount: float) -> VGroup:
        return chips(amount, who).move_to([*self.BETS[who], 0])

    def board_slot(self, i: int, height: float = 1.12) -> np.ndarray:
        return np.array([(i - 2) * height * 0.8, -0.05, 0])


# --------------------------------------------------------------------------- #
# Annotations
# --------------------------------------------------------------------------- #

class QuestionSlip(VGroup):
    """A torn slip of paper with a question on it, and a pencil line that runs out."""

    def __init__(self, *rows: str, size: float = 40):
        super().__init__()
        text = VGroup(*[handwritten(r, size) for r in rows]).arrange(DOWN, buff=0.16)
        w, h = text.width + 1.3, text.height + 0.95
        rng = np.random.default_rng(len(rows[0]))
        edge = [np.array([x, -h / 2 + rng.uniform(-0.035, 0.035), 0]) for x in np.linspace(w / 2, -w / 2, 34)]
        paper = Polygon(np.array([-w / 2, h / 2, 0]), np.array([w / 2, h / 2, 0]), *edge, stroke_width=0,
                        fill_color=PAPER, fill_opacity=1)
        text.move_to([0, 0.12, 0])
        self.paper, self.text = paper, text
        self.timer = Line([-w / 2 + 0.45, -h / 2 + 0.25, 0], [w / 2 - 0.45, -h / 2 + 0.25, 0], color=RED, stroke_width=6)
        self.add(paper, text, self.timer)
        self.rotate(0.012)
        self.set_z_index(20)


def note(text: str, size: float = 30, color: str = DUST) -> VMobject:
    """A quiet margin note."""
    return italic(text, size, color)


def pointer(start, end, color: str = DUST, bend: float = 0.6) -> CurvedArrow:
    return CurvedArrow(np.array([*start, 0.0][:3]), np.array([*end, 0.0][:3]), angle=bend, color=color, stroke_width=3.5,
                       tip_length=0.18)


def cross(size: float = 0.4, color: str = RED) -> VGroup:
    s = size / 2
    return VGroup(Line([-s, -s, 0], [s, s, 0], color=color, stroke_width=8), Line([-s, s, 0], [s, -s, 0], color=color, stroke_width=8))


def tick(size: float = 0.4, color: str = GREEN) -> VMobject:
    mark = VMobject(stroke_color=color, stroke_width=8)
    return mark.set_points_as_corners([np.array(p) * size for p in ([-0.5, 0, 0], [-0.12, -0.4, 0], [0.55, 0.45, 0])])


def fan_of(cards: str, height: float = 1.3, spread: float = 0.28) -> VGroup:
    """Cards held like a hand of cards."""
    row = card_row(cards, height, -height * 0.32)
    n = len(row)
    for i, c in enumerate(row):
        k = i - (n - 1) / 2
        c.rotate(-k * spread / max(1, n - 1) * 1.6).shift(DOWN * 0.05 * k * k)
    return row
