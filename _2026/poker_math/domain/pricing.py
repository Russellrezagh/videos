"""Money: what a decision costs, what it can win, and the break-even point."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Bet:
    """`amount` pushed into a pot of `pot`. The same object prices both sides."""

    pot: float
    amount: float

    # --- the player facing the bet ------------------------------------------
    @property
    def final_pot(self) -> float:
        return self.pot + 2 * self.amount

    @property
    def price(self) -> float:
        """Share of the final pot the caller pays = how often a call must win."""
        return self.amount / self.final_pot

    def call_ev(self, chance: float) -> float:
        return chance * (self.pot + self.amount) - (1 - chance) * self.amount

    def ledger(self, one_in: int) -> tuple[float, float]:
        """(what one win pays, what the other `one_in` - 1 calls lose together)."""
        return self.pot + self.amount, (one_in - 1) * self.amount

    # --- the player making the bet ------------------------------------------
    @property
    def bluff_break_even(self) -> float:
        """How often a hopeless bluff must make them fold."""
        return self.amount / (self.pot + self.amount)

    def semi_bluff_break_even(self, chance_when_called: float) -> float:
        """Folds needed when a call still leaves you `chance_when_called` to win.

        Assumes no raise and no further betting.
        """
        called = self.call_ev(chance_when_called)
        return max(0.0, -called / (self.pot - called))

    # --- equilibrium ----------------------------------------------------------
    @property
    def balanced_bluff_share(self) -> float:
        """Share of river bets that should be bluffs so that a call breaks even."""
        return self.price
