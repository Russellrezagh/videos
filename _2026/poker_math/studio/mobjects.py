"""Things on the table. Each one draws a domain object and nothing else."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, PI, Circle, DashedVMobject, Line, Polygon, Rectangle, RoundedRectangle, SVGMobject,
    Triangle, VGroup, VMobject,
)

from domain.cards import Card, Suit
from domain.cards import cards as parse_cards

from .paths import BUILD
from .theme import (
    BAD, CARD, CARD_BACK, CARD_BLACK, CARD_RED, CHANCE, GOOD, IVORY, LINE, MUTED, NIGHT, PANEL, PRICE, bold, serif,
    words,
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
    shape = _suit_template(suit).copy()
    color = color or (CARD_RED if suit.is_red else CARD_BLACK)
    return shape.set_fill(color, 1).set_stroke(width=0).scale_to_fit_height(height)


class CardMob(VGroup):
    """A playing card, 1.0 x 1.4 before scaling. Flip with `face_down` pairs."""

    W, H = 1.0, 1.4

    def __init__(self, card: Card | str | None = None, height: float = 1.4, shadow: bool = True):
        super().__init__()
        self.card = parse_cards(card)[0] if isinstance(card, str) else card
        w, h = self.W, self.H
        if shadow:
            self.add(RoundedRectangle(width=w, height=h, corner_radius=0.09, stroke_width=0, fill_color="#000000",
                                      fill_opacity=0.32).shift(0.035 * RIGHT + 0.05 * DOWN))
        self.base = RoundedRectangle(width=w, height=h, corner_radius=0.09, stroke_width=0, fill_color=CARD,
                                     fill_opacity=1)
        self.add(self.base)
        if self.card is None:
            self._draw_back(w, h)
        else:
            self._draw_face(w, h)
        self.scale(height / h)

    def _draw_face(self, w: float, h: float) -> None:
        color = CARD_RED if self.card.suit.is_red else CARD_BLACK
        rank = serif(self.card.rank.label, 40, color, weight="BOLD").scale_to_fit_height(0.30)
        if rank.width > 0.38:
            rank.stretch_to_fit_width(0.38)
        pip = suit_shape(self.card.suit, 0.2)
        rank.move_to([-w / 2 + 0.26, h / 2 - 0.27, 0])
        pip.next_to(rank, DOWN, buff=0.07)
        big = suit_shape(self.card.suit, 0.54).move_to([0.13, -0.27, 0])
        self.add(rank, pip, big)

    def _draw_back(self, w: float, h: float) -> None:
        inner = RoundedRectangle(width=w - 0.12, height=h - 0.12, corner_radius=0.06, stroke_width=0,
                                 fill_color=CARD_BACK, fill_opacity=1)
        frame = RoundedRectangle(width=w - 0.22, height=h - 0.22, corner_radius=0.04, stroke_color="#E8C48A",
                                 stroke_width=1.2, fill_opacity=0)
        lattice = VGroup()
        for r in range(5):
            for c in range(3):
                p = np.array([(c - 1) * 0.24, (r - 2) * 0.23, 0])
                lattice.add(Polygon(p + 0.095 * UP, p + 0.095 * RIGHT, p + 0.095 * DOWN, p + 0.095 * LEFT,
                                    stroke_width=0, fill_color="#C9785F", fill_opacity=0.75))
        self.add(inner, frame, lattice)


def card_row(text: str, height: float = 1.4, buff: float = 0.14) -> VGroup:
    """'Kh 9h ??' -> a row of cards; '??' is face down."""
    row = VGroup(*[CardMob(None if t == "??" else t, height) for t in text.split()])
    return row.arrange(RIGHT, buff=buff)


def mini_card(card: Card, height: float = 0.62) -> VGroup:
    """Small, cheap card for showing the whole deck at once."""
    w = height * 0.74
    color = CARD_RED if card.suit.is_red else CARD_BLACK
    base = RoundedRectangle(width=w, height=height, corner_radius=height * 0.1, stroke_width=0, fill_color=CARD,
                            fill_opacity=1)
    rank = serif(card.rank.label, 30, color).scale_to_fit_height(height * 0.33)
    rank.move_to(base.get_center() + UP * height * 0.2)
    pip = suit_shape(card.suit, height * 0.32).move_to(base.get_center() + DOWN * height * 0.2)
    return VGroup(base, rank, pip)


# --------------------------------------------------------------------------- #
# Money
# --------------------------------------------------------------------------- #
CHIP_COLORS = {"pot": "#2F8F5B", "them": "#C8443A", "you": "#3E7FC1", "plain": "#6E7F78"}
CHIP_VALUE = 5  # every chip is worth $5, so stack height is honest


def chip(owner: str = "pot", width: float = 0.62) -> VGroup:
    h = width * 0.2
    body = RoundedRectangle(width=width, height=h, corner_radius=h * 0.42, stroke_color="#000000", stroke_width=1,
                            stroke_opacity=0.5, fill_color=CHIP_COLORS[owner], fill_opacity=1)
    notches = VGroup(*[
        Rectangle(width=width * 0.11, height=h * 0.98, stroke_width=0, fill_color="#F4EEDF", fill_opacity=0.92)
        .move_to([x * width, 0, 0]) for x in (-0.27, 0, 0.27)
    ])
    return VGroup(body, notches)


def chips(amount: float, owner: str = "pot", width: float = 0.62, per_stack: int = 10) -> VGroup:
    """Side view of `amount` dollars in $5 chips."""
    count = int(round(amount / CHIP_VALUE))
    stacks = VGroup()
    for i in range(0, count, per_stack):
        stacks.add(VGroup(*[chip(owner, width).move_to([0, j * width * 0.185, 0])
                            for j in range(min(per_stack, count - i))]))
    return stacks.arrange(RIGHT, buff=width * 0.14, aligned_edge=DOWN)


def money(amount: float, size: float = 44, color: str = IVORY, sign: bool = False) -> VMobject:
    prefix = ("+" if amount > 0 else "−" if amount < 0 else "") if sign else ""
    return bold(f"{prefix}${abs(amount):,.0f}", size, color)


def tag(text: str, color: str = MUTED, size: float = 24, fill: str = PANEL) -> VGroup:
    label = bold(text, size, color)
    box = RoundedRectangle(width=label.width + 0.42, height=label.height + 0.28, corner_radius=0.13,
                           stroke_color=color, stroke_width=1.4, stroke_opacity=0.7, fill_color=fill, fill_opacity=0.9)
    return VGroup(box, label.move_to(box))


def panel(width: float, height: float, color: str = LINE, fill_opacity: float = 0.82) -> RoundedRectangle:
    return RoundedRectangle(width=width, height=height, corner_radius=0.18, stroke_color=color, stroke_width=1.5,
                            fill_color=PANEL, fill_opacity=fill_opacity)


def fraction(top: VMobject, bottom: VMobject, color: str = IVORY, buff: float = 0.16) -> VGroup:
    bar = Line(LEFT, RIGHT, color=color, stroke_width=4).set_width(max(top.width, bottom.width) + 0.3)
    return VGroup(top.next_to(bar, UP, buff=buff), bar, bottom.next_to(bar, DOWN, buff=buff))


def player(name: str, color: str = MUTED, scale: float = 1.0) -> VGroup:
    """A plain seated figure: head and shoulders."""
    head = Circle(radius=0.2, stroke_width=0, fill_color=color, fill_opacity=1).shift(UP * 0.3)
    body = VMobject(stroke_width=0, fill_color=color, fill_opacity=1)
    body.start_new_path(np.array([-0.42, -0.3, 0]))
    body.add_cubic_bezier_curve_to(*np.array([[-0.42, 0.18, 0], [0.42, 0.18, 0], [0.42, -0.3, 0]]))
    body.add_line_to(np.array([-0.42, -0.3, 0]))
    figure = VGroup(head, body)
    label = bold(name, 22, color).next_to(figure, DOWN, buff=0.12)
    return VGroup(figure, label).scale(scale)


# --------------------------------------------------------------------------- #
# The meter: every decision in the video is read off this one picture
# --------------------------------------------------------------------------- #

class PriceMeter(VGroup):
    """A bar for the chance of winning, and a gold line for the price to beat."""

    def __init__(self, width: float = 9.0, height: float = 0.62, top: float = 0.6):
        super().__init__()
        self.w, self.h, self.top = width, height, top
        self.track = RoundedRectangle(width=width, height=height, corner_radius=0.1, stroke_color=LINE,
                                      stroke_width=1.5, fill_color=NIGHT, fill_opacity=0.75)
        self.ticks = VGroup()
        steps = int(round(top * 10))
        for i in range(steps + 1):
            x = -width / 2 + width * i / steps
            self.ticks.add(words(f"{i * 10}%", 19, MUTED).move_to([x, -height / 2 - 0.24, 0]))
        self.add(self.track, self.ticks)

    def x_of(self, p: float) -> np.ndarray:
        return self.track.get_left() + RIGHT * self.w * self.track.width / self.w * p / self.top

    def bar(self, p: float, color: str = CHANCE) -> RoundedRectangle:
        width = max(0.02, self.track.width * p / self.top)
        r = min(0.1, width / 2.2)
        bar = RoundedRectangle(width=width, height=self.track.height - 0.1, corner_radius=r * 0.8, stroke_width=0,
                               fill_color=color, fill_opacity=0.95)
        return bar.move_to(self.track.get_left() + RIGHT * width / 2)

    def zone(self, start: float, end: float, color: str) -> Rectangle:
        a, b = self.x_of(start), self.x_of(end)
        return Rectangle(width=b[0] - a[0] - 0.08, height=self.track.height - 0.1, stroke_width=0,
                         fill_color=color, fill_opacity=0.22).move_to((a + b) / 2)

    def line(self, p: float, color: str = PRICE) -> VGroup:
        x = self.x_of(p)
        half = self.track.height / 2 + 0.16
        stroke = Line(x + DOWN * half, x + UP * half, color=color, stroke_width=6)
        head = Triangle(stroke_width=0, fill_color=color, fill_opacity=1).scale(0.11).rotate(PI)
        head.next_to(stroke, UP, buff=0)
        return VGroup(stroke, head)


class HandTable(VGroup):
    """One poker decision laid out: opponent on top, board in the middle, you below."""

    BOARD_Y, HERO_Y, VILLAIN_Y, SIDE = 0.75, -2.35, 3.05, 5.2

    def __init__(self, hero: str, board: str, pot: float, bet: float | None = None, card: float = 1.62):
        super().__init__()
        self.board = card_row(board, card).move_to([0, self.BOARD_Y, 0])
        self.hero = card_row(hero, card * 1.18).move_to([0, self.HERO_Y, 0])
        self.villain = card_row("?? ??", 0.95, 0.08).move_to([0.55, self.VILLAIN_Y, 0])
        self.villain_name = bold("OPPONENT", 22, MUTED).next_to(self.villain, LEFT, buff=0.3)
        self.hero_name = bold("YOU", 22, MUTED).next_to(self.hero, LEFT, buff=0.35)
        self.pot = self.stake(pot, "pot", "in the pot", -self.SIDE)
        self.add(self.board, self.hero, self.villain, self.villain_name, self.hero_name, self.pot)
        self.bet = None
        if bet is not None:
            self.bet = self.stake(bet, "them", "they bet", self.SIDE)
            self.add(self.bet)

    def stake(self, amount: float, owner: str, label: str, x: float) -> VGroup:
        stack = chips(amount, owner, 0.66)
        value = money(amount, 54, PRICE if owner == "them" else IVORY)
        text = words(label, 24, MUTED)
        value.move_to([x, self.BOARD_Y - 0.45, 0])
        text.next_to(value, DOWN, buff=0.14)
        stack.next_to(value, UP, buff=0.24)
        return VGroup(stack, value, text)

    def empty_slot(self) -> VGroup:
        """Where the next board card will land."""
        cards_shown = self.board
        h = cards_shown.height * 0.98
        box = DashedVMobject(RoundedRectangle(width=h / 1.4, height=h, corner_radius=0.1), num_dashes=34)
        box.set_stroke(MUTED, 3)
        mark = serif("?", 60, MUTED).move_to(box)
        return VGroup(box, mark).next_to(cards_shown, RIGHT, buff=0.16)


def cross(size: float = 0.5, color: str = BAD, width: float = 10) -> VGroup:
    s = size / 2
    return VGroup(Line([-s, -s, 0], [s, s, 0], color=color, stroke_width=width),
                  Line([-s, s, 0], [s, -s, 0], color=color, stroke_width=width))


def check(size: float = 0.5, color: str = GOOD, width: float = 10) -> VMobject:
    s = size / 2
    mark = VMobject(stroke_color=color, stroke_width=width)
    mark.set_points_as_corners(np.array([[-s, 0, 0], [-0.25 * s, -0.75 * s, 0], [s, 0.8 * s, 0]]))
    return mark
