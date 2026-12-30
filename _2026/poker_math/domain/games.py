"""Two small games that carry the big ideas: balance, and the long run."""
from __future__ import annotations

from dataclasses import dataclass
from math import comb, log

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


@dataclass(frozen=True)
class BentCoin:
    """An even-money bet you win slightly more often than you lose."""

    chance: float = 0.55

    def chance_ahead_after(self, flips: int) -> float:
        p, q = self.chance, 1 - self.chance
        if flips <= 200:
            return sum(comb(flips, k) * p**k * q**(flips - k) for k in range(flips // 2 + 1, flips + 1))
        from scipy.stats import binom
        return float(binom.sf(flips // 2, flips, p))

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


def repeated_decision(bet: Bet, chance: float, times: int, players: int, seed: int) -> np.ndarray:
    """Bankroll paths (players, times + 1) from making the same call again and again."""
    rng = np.random.default_rng(seed)
    wins = rng.random((players, times)) < chance
    results = np.where(wins, bet.pot + bet.amount, -bet.amount)
    return np.concatenate([np.zeros((players, 1)), results.cumsum(axis=1)], axis=1)
