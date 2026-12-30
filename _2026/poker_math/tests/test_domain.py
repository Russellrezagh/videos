"""Checks the arithmetic the video teaches against independent facts.

Run from this directory:  python -m pytest tests
"""
from itertools import combinations
from math import isclose

import numpy as np
import pytest

from domain.cards import FULL_DECK, cards, unseen
from domain.chances import Draw, chance_unpaired_hand_pairs_the_flop
from domain.games import BentCoin, RiverGame
from domain.hands import (
    HandCategory, TOTAL_FIVE_CARD_HANDS, best_category, best_values, category_of, equity, five_card_counts,
)
from domain.pricing import Bet
from domain.ranges import Range, all_starting_hands, equity_vs_range

TURN_BET = Bet(pot=100, amount=50)
SMALL_BET = Bet(pot=100, amount=25)
FLUSH_ON_TURN = Draw(outs=9, board_cards=4)


def test_evaluator_reproduces_the_counted_category_totals():
    """Deal all 2,598,960 hands and compare with the combinatorial formulas."""
    all_hands = np.array(list(combinations(range(52), 5)))
    tally = np.zeros(9, dtype=int)
    for chunk in np.array_split(all_hands, 8):
        tally += np.bincount(category_of(best_values(chunk)), minlength=9)
    assert dict(enumerate(tally)) == {int(k): v for k, v in five_card_counts().items()}
    assert tally.sum() == TOTAL_FIVE_CARD_HANDS == 2_598_960


@pytest.mark.parametrize("hand, expected", [
    ("Ah 2c 3d 4s 5h Kd Kc", HandCategory.STRAIGHT),
    ("Ah Kh Qh Jh Th 2c 2d", HandCategory.STRAIGHT_FLUSH),
    ("9h 9c 9d 4s 4h 4d Kc", HandCategory.FULL_HOUSE),
    ("Ah 2h 3h 4h 5s 9h Kc", HandCategory.FLUSH),
])
def test_seven_card_edge_cases(hand, expected):
    assert best_category(cards(hand)) is expected


def test_the_opening_hand_has_exactly_nine_outs():
    hero, board, villain = cards("6h 5h"), cards("Kh 9h 2c Js"), cards("Ad Kc")
    outs = [c for c in unseen(*hero, *board, *villain)
            if equity(hero, villain, (*board, c)) == 1.0]
    assert len(outs) == 9 and all(c.suit.value == "h" for c in outs)


def test_quiz_hands_have_the_outs_we_claim():
    # gutshot: only an eight completes the straight
    straights = [c for c in unseen(*cards("Td 9d 7c 6s 2h Kd"))
                 if best_category(cards("Td 9d 7c 6s 2h Kd") + (c,)) is HandCategory.STRAIGHT]
    assert len(straights) == 4
    # flush draw + open-ended straight draw
    hero, flop = cards("8h 7h"), cards("9h 6h Kc")
    made = [c for c in unseen(*hero, *flop)
            if best_category((*hero, *flop, c)) >= HandCategory.STRAIGHT]
    assert len(made) == 15


def test_draw_chances():
    assert isclose(FLUSH_ON_TURN.chance, 9 / 46)
    assert isclose(Draw(9, 3).chance, 1 - (38 / 47) * (37 / 46))
    assert isclose(FLUSH_ON_TURN.shortcut, 0.18) and isclose(Draw(9, 3).shortcut, 0.36)


def test_prices_and_the_opening_decision():
    assert isclose(TURN_BET.price, 0.25) and isclose(SMALL_BET.price, 1 / 6)
    assert TURN_BET.call_ev(FLUSH_ON_TURN.chance) < 0 < SMALL_BET.call_ev(FLUSH_ON_TURN.chance)
    for size in (0.25, 0.5, 1, 2, 50):
        bet = Bet(1, size)
        assert isclose(bet.call_ev(bet.price), 0, abs_tol=1e-12)
        assert bet.price < 0.5


def test_bluff_break_even_points_are_where_profit_is_zero():
    f = TURN_BET.bluff_break_even
    assert isclose(f * 100 - (1 - f) * 50, 0, abs_tol=1e-9)
    p = FLUSH_ON_TURN.chance
    f = TURN_BET.semi_bluff_break_even(p)
    assert isclose(f * 100 + (1 - f) * TURN_BET.call_ev(p), 0, abs_tol=1e-9)
    assert f < 0.10


@pytest.mark.parametrize("size", [0.5, 1.0, 2.0])
def test_river_game_balance_is_a_saddle_point(size):
    game = RiverGame(Bet(1.0, size))
    x, c = game.balanced_bluff, game.balanced_call
    value = game.profit(x, c)
    for other in np.linspace(0, 1, 11):
        assert isclose(game.profit(other, c), value)  # bluffer cannot gain
        assert isclose(game.profit(x, other), value)  # caller cannot gain
    assert isclose(game.bluffs_among_bets, game.bet.balanced_bluff_share)


def test_ranges():
    assert len(all_starting_hands()) == 169
    assert Range.anything().combo_count() == 1326
    assert Range.of("AA", "KK").combo_count() == 12
    assert Range.of("AK").combo_count() == 16
    assert Range.of("AA").combo_count(dead=cards("Ah")) == 3


def test_known_preflop_equities():
    """Published figure for aces over kings, averaged over suits, is 81.9%."""
    assert equity_vs_range(cards("Ah Ad"), Range.of("KK")) == pytest.approx(0.819, abs=0.002)


def test_queens_against_a_tight_range():
    assert equity_vs_range(cards("Qh Qs"), Range.of("AA", "KK", "AK")) == pytest.approx(0.40, abs=0.01)


def test_bent_coin():
    coin = BentCoin(0.55)
    assert isclose(coin.best_fraction, 0.10)
    assert coin.growth(coin.best_fraction) > max(coin.growth(0.05), coin.growth(0.15))
    assert coin.ruin_fraction == pytest.approx(0.2, abs=0.01)


def test_two_cards_miss_the_flop_two_times_in_three():
    assert 1 - chance_unpaired_hand_pairs_the_flop() == pytest.approx(0.676, abs=0.001)


def test_deck():
    assert len(set(FULL_DECK)) == 52
