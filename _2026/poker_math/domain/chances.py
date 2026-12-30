"""From outs to probability, exactly and by the at-the-table shortcut."""
from __future__ import annotations

from dataclasses import dataclass
from math import comb

HOLE_CARDS = 2


@dataclass(frozen=True)
class Draw:
    """A hand that is behind now and has `outs` cards that put it ahead."""

    outs: int
    board_cards: int  # 3 on the flop, 4 on the turn

    @property
    def unseen(self) -> int:
        return 52 - HOLE_CARDS - self.board_cards

    @property
    def cards_to_come(self) -> int:
        return 5 - self.board_cards

    @property
    def chance(self) -> float:
        """Probability at least one out arrives by the river."""
        misses = comb(self.unseen - self.outs, self.cards_to_come)
        return 1 - misses / comb(self.unseen, self.cards_to_come)

    @property
    def shortcut(self) -> float:
        """Rule of 2 and 4: outs x 2% per card still to come."""
        return self.outs * 2 * self.cards_to_come / 100


FLUSH_DRAW = 9
OPEN_ENDED = 8
TWO_OVERCARDS = 6
GUTSHOT = 4
FLUSH_AND_STRAIGHT_DRAW = 15


def chance_unpaired_hand_pairs_the_flop() -> float:
    """Two different ranks in hand: chance the flop contains at least one of them."""
    return 1 - comb(50 - 6, 3) / comb(50, 3)
