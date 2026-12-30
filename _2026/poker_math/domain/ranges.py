"""What could they have? Starting hands, ranges, and updating them on evidence."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import Iterable, Mapping

from .cards import Card, Rank, Suit
from .hands import equity

TOTAL_COMBOS = 1326  # C(52, 2)
RANKS_HIGH_TO_LOW = tuple(sorted(Rank, reverse=True))


@dataclass(frozen=True)
class StartingHand:
    """One of the 169 strategically different holdings, e.g. 'QQ', 'AKs', 'T9o'."""

    high: Rank
    low: Rank
    suited: bool = False

    @classmethod
    def parse(cls, text: str) -> "StartingHand":
        return cls(Rank.from_letter(text[0]), Rank.from_letter(text[1]), text.endswith("s"))

    @property
    def is_pair(self) -> bool:
        return self.high == self.low

    @property
    def grid_position(self) -> tuple[int, int]:
        """(row, column) in the usual 13x13 chart: suited above the diagonal."""
        hi, lo = 14 - self.high, 14 - self.low
        return (hi, lo) if (self.suited or self.is_pair) else (lo, hi)

    @property
    def combos(self) -> tuple[tuple[Card, Card], ...]:
        if self.is_pair:
            return tuple((Card(self.high, a), Card(self.high, b)) for a, b in combinations(Suit, 2))
        return tuple(
            (Card(self.high, a), Card(self.low, b))
            for a, b in product(Suit, Suit)
            if (a == b) == self.suited
        )

    def __str__(self) -> str:
        tail = "" if self.is_pair else ("s" if self.suited else "o")
        return self.high.letter + self.low.letter + tail


def all_starting_hands() -> tuple[StartingHand, ...]:
    hands = []
    for row, a in enumerate(RANKS_HIGH_TO_LOW):
        for col, b in enumerate(RANKS_HIGH_TO_LOW):
            hands.append(StartingHand(max(a, b), min(a, b), suited=col > row))
    return tuple(hands)


@dataclass(frozen=True)
class Range:
    """A belief: weight in [0, 1] for each starting hand."""

    weights: Mapping[StartingHand, float]

    @classmethod
    def anything(cls) -> "Range":
        return cls({h: 1.0 for h in all_starting_hands()})

    @classmethod
    def of(cls, *names: str) -> "Range":
        """'AK' means suited and offsuit; 'QQ', 'AKs', 'T9o' mean what they say."""
        hands = []
        for name in names:
            if len(name) == 2 and name[0] != name[1]:
                hands += [StartingHand.parse(name + "s"), StartingHand.parse(name + "o")]
            else:
                hands.append(StartingHand.parse(name))
        return cls({h: 1.0 for h in hands})

    def updated(self, likelihood: Mapping[StartingHand, float]) -> "Range":
        """Bayes: new belief is proportional to old belief x chance they'd act this way."""
        new = {h: w * likelihood.get(h, 0.0) for h, w in self.weights.items()}
        return Range({h: w for h, w in new.items() if w > 0})

    def combo_count(self, dead: Iterable[Card] = ()) -> float:
        return sum(self.combos_of(h, dead) for h in self.weights)

    def combos_of(self, hand: StartingHand, dead: Iterable[Card] = ()) -> float:
        dead = set(dead)
        live = sum(1 for combo in hand.combos if not dead & set(combo))
        return live * self.weights.get(hand, 0.0)

    @property
    def share_of_all_hands(self) -> float:
        return self.combo_count() / TOTAL_COMBOS


def equity_vs_range(hero: tuple[Card, Card], villain: Range, board: tuple[Card, ...] = ()) -> float:
    """Exact equity against every live combo, weighted by belief."""
    total = weight = 0.0
    cache: dict[tuple, float] = {}
    for hand, belief in villain.weights.items():
        for combo in hand.combos:
            if set(combo) & (set(hero) | set(board)):
                continue
            key = _suit_pattern(hero, combo) if not board else combo
            if key not in cache:
                cache[key] = equity(hero, combo, board)
            total += belief * cache[key]
            weight += belief
    return total / weight


def _suit_pattern(hero: tuple[Card, Card], villain: tuple[Card, Card]) -> tuple:
    """Preflop matchups that differ only by renaming suits have the same equity."""
    best = None
    for h in (hero, hero[::-1]) if hero[0].rank == hero[1].rank else (hero,):
        for v in (villain, villain[::-1]) if villain[0].rank == villain[1].rank else (villain,):
            names: dict[Suit, int] = {}
            pattern = tuple((c.rank, names.setdefault(c.suit, len(names))) for c in (*h, *v))
            best = pattern if best is None or pattern < best else best
    return best
