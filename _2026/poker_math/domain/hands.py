"""Showdown: which five cards beat which.

The evaluator is compiled so equities can be computed by exact enumeration of every
possible board instead of by sampling.
"""
from __future__ import annotations

from enum import IntEnum
from itertools import combinations
from math import comb
from typing import Sequence

import numpy as np
from numba import njit

from .cards import Card, unseen


class HandCategory(IntEnum):
    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8

    @property
    def label(self) -> str:
        return self.name.replace("_", " ").capitalize()


TOTAL_FIVE_CARD_HANDS = comb(52, 5)


def five_card_counts() -> dict[HandCategory, int]:
    """How many of the 2,598,960 five-card hands fall in each category."""
    C = comb
    straight_flush = 10 * 4
    flush = C(13, 5) * 4 - straight_flush
    straight = 10 * 4**5 - straight_flush
    counts = {
        HandCategory.STRAIGHT_FLUSH: straight_flush,
        HandCategory.FOUR_OF_A_KIND: 13 * 48,
        HandCategory.FULL_HOUSE: 13 * C(4, 3) * 12 * C(4, 2),
        HandCategory.FLUSH: flush,
        HandCategory.STRAIGHT: straight,
        HandCategory.THREE_OF_A_KIND: 13 * C(4, 3) * C(12, 2) * 4**2,
        HandCategory.TWO_PAIR: C(13, 2) * C(4, 2) ** 2 * 11 * 4,
        HandCategory.ONE_PAIR: 13 * C(4, 2) * C(12, 3) * 4**3,
    }
    counts[HandCategory.HIGH_CARD] = TOTAL_FIVE_CARD_HANDS - sum(counts.values())
    return counts


ROYAL_FLUSH_COUNT = 4


# --------------------------------------------------------------------------- #
# Evaluator
# --------------------------------------------------------------------------- #

@njit(cache=True)
def _straight_high(mask: int) -> int:
    """mask: bit r set when rank index r (0 = two .. 12 = ace) is present. -1 if none."""
    wheel = (mask << 1) | ((mask >> 12) & 1)  # the ace also plays low
    for top in range(13, 3, -1):
        if (wheel >> (top - 4)) & 31 == 31:
            return top - 1
    return -1


@njit(cache=True)
def _pack(category: int, mask: int, kickers: int, first: int, second: int) -> int:
    """category, then up to two made ranks, then the highest `kickers` ranks of mask."""
    value, used = category, 0
    for made in (first, second):
        if made >= 0:
            value = value * 14 + made + 1
            used += 1
    r = 12
    while kickers > 0 and r >= 0:
        if (mask >> r) & 1:
            value = value * 14 + r + 1
            kickers -= 1
            used += 1
        r -= 1
    for _ in range(5 - used):
        value *= 14
    return value


@njit(cache=True)
def _value(hand: np.ndarray) -> int:
    counts = np.zeros(13, np.int64)
    suit_masks = np.zeros(4, np.int64)
    suit_sizes = np.zeros(4, np.int64)
    for c in hand:
        counts[c % 13] += 1
        suit_masks[c // 13] |= 1 << (c % 13)
        suit_sizes[c // 13] += 1

    mask, quad, trip, pair, second = 0, -1, -1, -1, -1
    for r in range(12, -1, -1):
        n = counts[r]
        if n:
            mask |= 1 << r
        if n == 4:
            quad = max(quad, r)
        elif n == 3 and trip < 0:
            trip = r
        elif n >= 2:  # a second set of trips can only be used as a pair
            if pair < 0:
                pair = r
            elif second < 0:
                second = r

    flush = 0
    for s in range(4):
        if suit_sizes[s] >= 5:
            flush = suit_masks[s]

    if flush and _straight_high(flush) >= 0:
        return _pack(8, 0, 0, _straight_high(flush), -1)
    if quad >= 0:
        return _pack(7, mask & ~(1 << quad), 1, quad, -1)
    if trip >= 0 and pair >= 0:
        return _pack(6, 0, 0, trip, pair)
    if flush:
        return _pack(5, flush, 5, -1, -1)
    if _straight_high(mask) >= 0:
        return _pack(4, 0, 0, _straight_high(mask), -1)
    if trip >= 0:
        return _pack(3, mask & ~(1 << trip), 2, trip, -1)
    if second >= 0:
        return _pack(2, mask & ~(1 << pair) & ~(1 << second), 1, pair, second)
    if pair >= 0:
        return _pack(1, mask & ~(1 << pair), 3, pair, -1)
    return _pack(0, mask, 5, -1, -1)


@njit(cache=True)
def best_values(index_rows: np.ndarray) -> np.ndarray:
    """(n, k) card indices, k >= 5 -> comparable value of the best five cards."""
    out = np.empty(len(index_rows), np.int64)
    for i in range(len(index_rows)):
        out[i] = _value(index_rows[i])
    return out


def category_of(value: np.ndarray) -> np.ndarray:
    return value // 14**5


def best_category(hand: Sequence[Card]) -> HandCategory:
    value = best_values(np.array([[c.index for c in hand]]))
    return HandCategory(int(category_of(value)[0]))


@njit(cache=True)
def _share_won(hero: np.ndarray, villain: np.ndarray, board: np.ndarray, runouts: np.ndarray) -> float:
    b, need = len(board), runouts.shape[1]
    h, v = np.empty(2 + b + need, np.int64), np.empty(2 + b + need, np.int64)
    h[:2], v[:2] = hero, villain
    h[2:2 + b], v[2:2 + b] = board, board
    won = 0.0
    for i in range(len(runouts)):
        h[2 + b:], v[2 + b:] = runouts[i], runouts[i]
        a, z = _value(h), _value(v)
        won += 1.0 if a > z else (0.5 if a == z else 0.0)
    return won / len(runouts)


def equity(hero: Sequence[Card], villain: Sequence[Card], board: Sequence[Card] = ()) -> float:
    """Exact share of the pot hero wins, over every possible way the board can finish."""
    left = np.array([c.index for c in unseen(*hero, *villain, *board)])
    need = 5 - len(board)
    picks = np.fromiter(
        (i for combo in combinations(range(len(left)), need) for i in combo), np.int64
    ).reshape(comb(len(left), need), need)
    idx = lambda cs: np.array([c.index for c in cs], dtype=np.int64)
    return float(_share_won(idx(hero), idx(villain), idx(board), left[picks]))
