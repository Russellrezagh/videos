"""The recurring pictures. Each turns one number from the domain into something you can see."""
from __future__ import annotations

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, AnnularSector, Circle, DashedVMobject, Ellipse, Line, Rectangle, RoundedRectangle, Sector, Square,
    VGroup, TAU,
)

from domain.pricing import Bet

from .mobjects import block
from .theme import BLUE, CREAM, DUST, FAINT, GOLD, RED, SHADE, bold, italic

UNIT = 25  # money per block in a ledger


def pie(share: float, radius: float = 0.8) -> VGroup:
    """How often, as a slice."""
    rest = Circle(radius=radius, stroke_width=0, fill_color=RED, fill_opacity=0.38)
    win = Sector(radius=radius, angle=TAU * share, start_angle=TAU / 4 - TAU * share, stroke_width=0, fill_color=BLUE, fill_opacity=1)
    return VGroup(rest, win)


def futures(one_in: int, width: float = 0.9, height: float = 1.2, gap: float = 0.35) -> VGroup:
    """`one_in` equally likely futures; the first is the one you win."""
    row = VGroup()
    for i in range(one_in):
        color = BLUE if i == 0 else RED
        row.add(RoundedRectangle(width=width, height=height, corner_radius=0.1, stroke_color=color, stroke_width=3,
                                 fill_color=color, fill_opacity=0.9 if i == 0 else 0.22))
    return row.arrange(RIGHT, buff=gap)


class Ledger(VGroup):
    """Losses are holes in the ground, one win is a tower. Does the tower fill the holes?

    Every block is worth the same, so what you see is the expected value.
    """

    def __init__(self, losses: int, loss: float, win_from_pot: float, win_from_bet: float = 0, size: float = 0.62,
                 pitch: float = 1.55, ground: float = -0.4):
        super().__init__()
        self.size = size
        xs = (np.arange(losses + 1) - losses / 2) * pitch
        deep = int(round(loss / UNIT))
        half = pitch * (losses + 1) / 2 + 0.2
        self.holes, self.cells = VGroup(), []
        for x in xs[:-1]:
            hole = Rectangle(width=size + 0.06, height=deep * size + 0.03, stroke_color=RED, stroke_width=3, fill_color=RED,
                             fill_opacity=0.14).move_to([x, ground - deep * size / 2, 0])
            self.holes.add(hole)
            self.cells.append([np.array([x, ground - (d + 0.5) * size, 0]) for d in range(deep)])
        self.ground = VGroup(*[Line([a, ground, 0], [b, ground, 0], color=DUST, stroke_width=4) for a, b in
                               zip([-half, *[x + size / 2 + 0.03 for x in xs[:-1]]], [*[x - size / 2 - 0.03 for x in xs[:-1]], half])])
        self.tower = VGroup()
        for i in range(int(round((win_from_pot + win_from_bet) / UNIT))):
            color = GOLD if i < round(win_from_pot / UNIT) else RED
            self.tower.add(block(size, color).move_to([xs[-1], ground + (i + 0.5) * size, 0]))
        self.xs, self.floor = xs, ground
        self.add(self.ground, self.holes, self.tower)

    @property
    def fills(self) -> list[tuple]:
        """(block, destination), taking from the top of the tower and filling holes from the bottom up."""
        spots = [cell for column in self.cells for cell in reversed(column)]
        return list(zip(reversed(self.tower), spots))

    @property
    def left_over(self) -> VGroup:
        return VGroup(*self.tower[:max(0, len(self.tower) - sum(map(len, self.cells)))])

    @property
    def unfilled(self) -> VGroup:
        spots = [cell for column in self.cells for cell in reversed(column)][len(self.tower):]
        return VGroup(*[Square(self.size - 0.06, stroke_color=RED, stroke_width=4, fill_color=RED, fill_opacity=0.5).move_to(s) for s in spots])


def call_ledger(bet: Bet, one_in: int, **kwargs) -> Ledger:
    won, lost = bet.ledger(one_in)
    ledger = Ledger(one_in - 1, bet.amount, bet.pot, bet.amount, **kwargs)
    assert len(ledger.tower) * UNIT == won and len(ledger.cells) * bet.amount == lost
    return ledger


def bluff_ledger(bet: Bet, tries: int, **kwargs) -> Ledger:
    return Ledger(tries - 1, bet.amount, bet.pot, **kwargs)


class Comparison(VGroup):
    """How often you win, against how much of the pot you're paying for, on one scale."""

    def __init__(self, win: float, price: float, width: float = 9.0, height: float = 0.8, top: float = 0.5):
        super().__init__()
        self.scale_to = lambda p: width * p / top
        self.tracks = VGroup(*[RoundedRectangle(width=width, height=height, corner_radius=0.08, stroke_color=FAINT, stroke_width=2,
                                                fill_color=SHADE, fill_opacity=1) for _ in range(2)]).arrange(DOWN, buff=0.45)
        left = self.tracks.get_left()[0]
        bar = lambda p, color, track: Rectangle(width=self.scale_to(p), height=height - 0.1, stroke_width=0, fill_color=color,
                                                fill_opacity=1).move_to([left + self.scale_to(p) / 2 + 0.03, track.get_y(), 0])
        self.win = bar(win, BLUE, self.tracks[0])
        self.price = bar(price, GOLD, self.tracks[1])
        x = self.price.get_right()[0]
        self.line = DashedVMobject(Line([x, self.tracks[0].get_top()[1] + 0.1, 0], [x, self.tracks.get_bottom()[1] - 0.1, 0], color=GOLD,
                                        stroke_width=4), num_dashes=16)
        self.names = VGroup(italic("how often you win", 30, BLUE), italic("how much you're paying for", 30, GOLD))
        for name, track, side in zip(self.names, self.tracks, (UP, DOWN)):  # outside the pair, clear of the dashed line
            name.next_to(track, side, buff=0.14).align_to(track, LEFT)
        self.add(self.tracks, self.win, self.price, self.line, self.names)


def hundred(size: float = 0.36) -> VGroup:
    """A hundred squares: percent you can count."""
    return VGroup(*[Square(size * 0.9, stroke_width=1.5, stroke_color=FAINT, fill_color=SHADE, fill_opacity=1)
                    .move_to([(i % 10 - 4.5) * size, (4.5 - i // 10) * size, 0]) for i in range(100)])


def thought(width: float, height: float, tail_from, color: str = CREAM) -> VGroup:
    """A thought bubble whose dots lead back to whoever is thinking."""
    bubble = Ellipse(width=width, height=height, stroke_color=color, stroke_width=3, fill_color=SHADE, fill_opacity=0.96)
    out = VGroup(bubble)
    out.tail = lambda: VGroup(*[Circle(radius=r, stroke_color=color, stroke_width=3, fill_color=SHADE, fill_opacity=1).move_to(
        bubble.get_center() + (np.asarray(tail_from) - bubble.get_center()) * k) for r, k in ((0.13, 0.66), (0.08, 0.8))])
    return out


def door(label: str, color: str = BLUE, open_: bool = True, height: float = 2.6) -> VGroup:
    w = height * 0.5
    frame = Rectangle(width=w + 0.16, height=height + 0.08, stroke_color=DUST, stroke_width=5, fill_color=color if open_ else SHADE,
                      fill_opacity=0.85 if open_ else 1)
    parts = VGroup(frame)
    if open_:
        parts.add(Rectangle(width=w * 0.3, height=height, stroke_color=DUST, stroke_width=3, fill_color="#5A4A38", fill_opacity=1)
                  .align_to(frame, LEFT).shift(LEFT * 0.16 + DOWN * 0.02))
    else:
        parts.add(Circle(radius=0.07, stroke_width=0, fill_color=DUST, fill_opacity=1).move_to(frame.get_right() + LEFT * 0.24))
    if label:
        parts.add(italic(label, 32, CREAM if open_ else DUST).next_to(frame, DOWN, buff=0.25))
    return parts
