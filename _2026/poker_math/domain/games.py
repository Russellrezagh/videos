"""Small games that carry the big ideas: balance, stake size, and the long run."""
from __future__ import annotations

from dataclasses import dataclass
from math import log

import numpy as np

from .pricing import Bet


@dataclass(frozen=True)
class RiverGame:
    """The smallest honest model of bluffing.

    On the river you hold the winning hand half the time and nothing the other half.
    You always bet your winners. With nothing you bluff with frequency `bluff`.
    Your opponent, who can beat only a bluff, calls with frequency `call`.
    """

    bet: Bet

    def profit(self, bluff: float, call: float) -> float:
        pot, b = self.bet.pot, self.bet.amount
        with_winner = pot + call * b
        with_nothing = bluff * ((1 - call) * pot - call * b)
        return 0.5 * with_winner + 0.5 * with_nothing

    @property
    def balanced_bluff(self) -> float:
        """Bluffing frequency that makes the caller indifferent."""
        return self.bet.amount / (self.bet.pot + self.bet.amount)

    @property
    def balanced_call(self) -> float:
        """Calling frequency that makes the bluffer indifferent."""
        return self.bet.pot / (self.bet.pot + self.bet.amount)

    @property
    def bluffs_among_bets(self) -> float:
        return self.balanced_bluff / (1 + self.balanced_bluff)

    def pressure(self, bluff: float, call: float) -> tuple[float, float]:
        """Which way each player is pushed: toward whatever pays better against the other right now.

        Habits change slowly near 0% and 100%, which keeps both frequencies inside the square.
        """
        pot, b = self.bet.pot, self.bet.amount
        bluffing_pays = (1 - call) * pot - call * b
        calling_pays = bluff * (pot + b) - b
        return bluff * (1 - bluff) * bluffing_pays / (pot + b), call * (1 - call) * calling_pays / (pot + b)


@dataclass(frozen=True)
class BentCoin:
    """An even-money bet you win slightly more often than you lose."""

    chance: float = 0.55

    def growth(self, fraction: float) -> float:
        """Long-run growth per flip when staking `fraction` of the bankroll."""
        return self.chance * log(1 + fraction) + (1 - self.chance) * log(1 - fraction)

    @property
    def best_fraction(self) -> float:
        """Kelly: edge divided by odds; at even money that's just the edge."""
        return 2 * self.chance - 1

    @property
    def ruin_fraction(self) -> float:
        """Stake above which a winning game shrinks your bankroll."""
        lo, hi = self.best_fraction, 0.999
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.growth(mid) > 0 else (lo, mid)
        return lo


def careers(edge: float, players: int, checkpoints, seed: int) -> np.ndarray:
    """Running results, (players, checkpoints), of people who win `edge` per hand on average.

    One unit is the size of a typical swing in one hand. A strong winner makes about a
    hundredth of a swing per hand, which is why skill takes so long to show.
    """
    steps = np.diff(np.asarray(checkpoints, dtype=float), prepend=0)
    rng = np.random.default_rng(seed)
    return (edge * steps + np.sqrt(steps) * rng.normal(size=(players, len(steps)))).cumsum(axis=1)


def fortunes(coin: BentCoin, stake: float, players: int, flips: int, seed: int) -> np.ndarray:
    """Bankrolls (players, flips + 1), starting at 1, betting a fixed share of what's left."""
    rng = np.random.default_rng(seed)
    steps = np.where(rng.random((players, flips)) < coin.chance, 1 + stake, 1 - stake)
    return np.concatenate([np.ones((players, 1)), steps.cumprod(axis=1)], axis=1)
