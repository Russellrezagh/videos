"""One hand of no-limit hold'em, as a state machine that only allows legal play.

A `Hand` knows whose turn it is, what staying in costs, and when a betting round is over.
The film's demonstration hand is played on this, so every pile of chips on screen is legal.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, IntEnum


class Street(IntEnum):
    PREFLOP = 0
    FLOP = 3
    TURN = 4
    RIVER = 5

    @property
    def board_cards(self) -> int:
        return int(self)


class Move(Enum):
    BLIND = "blind"
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    BET = "bet"
    RAISE = "raise"


class IllegalMove(ValueError):
    pass


@dataclass(frozen=True)
class Action:
    player: str
    move: Move
    paid: int = 0       # chips that leave the player's stack now
    in_front: int = 0   # chips in front of the player afterwards


@dataclass
class Hand:
    """`seats` run clockwise from the small blind, so the last seat is the dealer button."""

    seats: tuple[str, ...]
    big_blind: int = 20
    street: Street = Street.PREFLOP
    collected: int = 0
    log: list[Action] = field(default_factory=list)

    def __post_init__(self):
        self.in_front = {s: 0 for s in self.seats}
        self.folded: set[str] = set()
        self.last_raise = self.big_blind
        self._pay(self.seats[0], self.big_blind // 2, Move.BLIND)
        self._pay(self.seats[1], self.big_blind, Move.BLIND)
        self._queue = list(self.seats[2:] + self.seats[:2])

    # --- what everyone can see ------------------------------------------------
    @property
    def players(self) -> tuple[str, ...]:
        return tuple(s for s in self.seats if s not in self.folded)

    @property
    def pot(self) -> int:
        return self.collected + sum(self.in_front.values())

    @property
    def highest_bet(self) -> int:
        return max(self.in_front.values())

    @property
    def to_act(self) -> str | None:
        return self._queue[0] if self._queue and len(self.players) > 1 else None

    @property
    def to_call(self) -> int:
        return self.highest_bet - self.in_front[self.to_act]

    @property
    def winner_by_folds(self) -> str | None:
        """The second way to win: be the last one left."""
        return self.players[0] if len(self.players) == 1 else None

    # --- the five things a player can do ----------------------------------------
    def fold(self) -> Action:
        player = self._take_turn()
        self.folded.add(player)
        return self._record(Action(player, Move.FOLD, 0, self.in_front[player]))

    def check(self) -> Action:
        if self.to_call:
            raise IllegalMove(f"{self.to_act} must call {self.to_call}, raise or fold")
        player = self._take_turn()
        return self._record(Action(player, Move.CHECK, 0, self.in_front[player]))

    def call(self) -> Action:
        if not self.to_call:
            raise IllegalMove("nothing to call")
        cost = self.to_call
        return self._pay(self._take_turn(), cost, Move.CALL)

    def bet(self, amount: int) -> Action:
        if self.highest_bet:
            raise IllegalMove("there is already a bet; raise instead")
        if amount < self.big_blind:
            raise IllegalMove(f"the smallest bet is {self.big_blind}")
        return self._push(amount, Move.BET)

    def raise_to(self, total: int) -> Action:
        if not self.highest_bet:
            raise IllegalMove("nothing to raise; bet instead")
        if total < self.highest_bet + self.last_raise:
            raise IllegalMove(f"raise to at least {self.highest_bet + self.last_raise}")
        return self._push(total, Move.RAISE)

    # --- the dealer -------------------------------------------------------------
    def next_street(self) -> Street:
        """Sweep the bets into the pot and turn over the next cards."""
        if self.to_act:
            raise IllegalMove(f"waiting for {self.to_act}")
        if self.street is Street.RIVER:
            raise IllegalMove("the last card is out; it's time for the showdown")
        self.collected, self.in_front = self.pot, {s: 0 for s in self.seats}
        self.street = {Street.PREFLOP: Street.FLOP, Street.FLOP: Street.TURN, Street.TURN: Street.RIVER}[self.street]
        self.last_raise = self.big_blind
        self._queue = [s for s in self.seats if s not in self.folded]
        return self.street

    # --- internals ----------------------------------------------------------------
    def _take_turn(self) -> str:
        if not self.to_act:
            raise IllegalMove("the betting is over")
        return self._queue.pop(0)

    def _push(self, total: int, move: Move) -> Action:
        player, before = self._take_turn(), self.highest_bet
        action = self._pay(player, total - self.in_front[player], move)
        self.last_raise = total - before
        i = self.seats.index(player)  # everyone else has to answer
        self._queue = [s for s in self.seats[i + 1:] + self.seats[:i] if s not in self.folded]
        return action

    def _pay(self, player: str, amount: int, move: Move) -> Action:
        self.in_front[player] += amount
        return self._record(Action(player, move, amount, self.in_front[player]))

    def _record(self, action: Action) -> Action:
        self.log.append(action)
        return action
