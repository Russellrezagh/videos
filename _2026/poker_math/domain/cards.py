"""Cards: the only physical objects in the domain."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum


class Suit(Enum):
    CLUBS = "c"
    DIAMONDS = "d"
    HEARTS = "h"
    SPADES = "s"

    @property
    def is_red(self) -> bool:
        return self in (Suit.DIAMONDS, Suit.HEARTS)


class Rank(IntEnum):
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14

    @property
    def letter(self) -> str:
        return "23456789TJQKA"[self - 2]

    @property
    def label(self) -> str:
        """What is printed on the card (ten is '10', not 'T')."""
        return "10" if self is Rank.TEN else self.letter

    @classmethod
    def from_letter(cls, letter: str) -> "Rank":
        return cls("23456789TJQKA".index(letter) + 2)


@dataclass(frozen=True)
class Card:
    rank: Rank
    suit: Suit

    @classmethod
    def parse(cls, text: str) -> "Card":
        """'Kh' -> king of hearts."""
        return cls(Rank.from_letter(text[0]), Suit(text[1]))

    @property
    def index(self) -> int:
        """0..51, grouped by suit."""
        return list(Suit).index(self.suit) * 13 + (self.rank - 2)

    def __str__(self) -> str:
        return self.rank.letter + self.suit.value


def cards(text: str) -> tuple[Card, ...]:
    """'Kh 9h 2c' -> three cards."""
    return tuple(Card.parse(t) for t in text.split())


FULL_DECK: tuple[Card, ...] = tuple(Card(r, s) for s in Suit for r in Rank)


def unseen(*seen: Card) -> tuple[Card, ...]:
    """Every card you cannot see. To you, each is equally likely to come next."""
    return tuple(c for c in FULL_DECK if c not in seen)
