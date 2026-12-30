"""The rules of play, and the hand shown in the film."""
import pytest

from domain.cards import cards
from domain.chances import FLUSH_DRAW, OPEN_ENDED, Draw
from domain.games import BentCoin, RiverGame, careers, fortunes
from domain.hands import HandCategory, best_category, five_card_counts
from domain.pricing import Bet
from domain.table import Hand, IllegalMove, Move, Street

SEATS = ("Red", "Green", "Purple", "Blue")


def demonstration() -> Hand:
    h = Hand(SEATS)
    h.fold(), h.call(), h.raise_to(40), h.fold(), h.call()
    h.next_street(), h.check(), h.check()
    h.next_street(), h.bet(25), h.call()
    h.next_street(), h.check(), h.bet(50), h.call()
    return h


def test_blinds_start_the_pot_and_the_seat_after_them_acts_first():
    h = Hand(SEATS)
    assert (h.pot, h.to_act, h.to_call) == (30, "Purple", 20)


def test_the_films_hand_is_legal_and_builds_the_pots_shown():
    pots = []
    h = Hand(SEATS)
    assert h.fold().player == "Purple"
    assert h.call().paid == 20
    assert h.raise_to(40).paid == 30
    assert h.fold().in_front == 20
    assert h.call().paid == 20
    for moves in ((h.check, h.check), (lambda: h.bet(25), h.call), (h.check, lambda: h.bet(50), h.call)):
        h.next_street()
        pots.append(h.pot)
        [m() for m in moves]
    assert pots == [100, 100, 150] and h.pot == 250
    assert h.players == ("Red", "Blue") and h.street is Street.RIVER and h.to_act is None
    assert demonstration().pot == 250


def test_showdown_in_the_film():
    board = cards("Kh 9h 2c Js 3h")
    assert best_category(cards("6h 5h") + board) is HandCategory.FLUSH
    assert best_category(cards("Kc Qd") + board) is HandCategory.ONE_PAIR


def test_illegal_moves_are_refused():
    h = Hand(SEATS)
    for move in (h.check, lambda: h.bet(50), lambda: h.raise_to(30), h.next_street):
        with pytest.raises(IllegalMove):
            move()


def test_last_player_left_wins_without_showing_cards():
    h = Hand(SEATS)
    h.fold(), h.raise_to(60), h.fold(), h.fold()
    assert h.winner_by_folds == "Blue" and h.to_act is None and h.log[-1].move is Move.FOLD


def test_rarer_hands_rank_higher():
    counts = five_card_counts()
    in_rank_order = [counts[c] for c in sorted(HandCategory)]
    assert in_rank_order == sorted(in_rank_order, reverse=True)
    assert 0.49 < counts[HandCategory.FLUSH] / counts[HandCategory.STRAIGHT] < 0.51


def test_filling_the_holes_agrees_with_expected_value():
    """The film's picture: does one win in five cover the four losses?"""
    won, lost = Bet(100, 25).ledger(5)
    assert (won, lost) == (125, 100) and Bet(100, 25).call_ev(1 / 5) == pytest.approx((won - lost) / 5)
    won, lost = Bet(100, 50).ledger(5)
    assert (won, lost) == (150, 200) and Bet(100, 50).call_ev(1 / 5) < 0


def test_quiz_answers():
    flush, straight = Draw(FLUSH_DRAW, 4).chance, Draw(OPEN_ENDED, 4).chance
    assert flush == pytest.approx(1 / 5, abs=0.005) and straight == pytest.approx(1 / 6, abs=0.01)
    assert Bet(100, 100).price == pytest.approx(1 / 3) and Bet(100, 50).price == 1 / 4
    assert Bet(100, 20).price == pytest.approx(1 / 7)
    assert Bet(100, 100).price > straight > Bet(100, 20).price
    assert Bet(100, 50).bluff_break_even == pytest.approx(1 / 3)


def test_players_chase_each_other_around_a_still_centre():
    from math import log
    g = RiverGame(Bet(100, 100))
    x, y = g.balanced_bluff, g.balanced_call
    assert g.pressure(x, y) == pytest.approx((0, 0))
    orbit = lambda a, b: x * log(a) + (1 - x) * log(1 - a) + y * log(b) + (1 - y) * log(1 - b)
    a, b = 0.2, 0.5
    start, dt = orbit(a, b), 0.01
    for _ in range(4000):
        da, db = g.pressure(a, b)
        ma, mb = g.pressure(a + da * dt / 2, b + db * dt / 2)
        a, b = a + ma * dt, b + mb * dt
    assert orbit(a, b) == pytest.approx(start, abs=1e-3)


def test_skill_shows_up_only_with_time():
    hands = [10, 1_000, 100_000]
    good, bad = careers(0.01, 100, hands, 1), careers(-0.01, 100, hands, 2)
    ahead = (good > 0).mean(axis=0) - (bad > 0).mean(axis=0)
    assert ahead[0] < 0.25 and ahead[2] > 0.95


def test_overbetting_a_winning_coin_goes_broke():
    coin = BentCoin(0.55)
    import numpy as np
    assert np.median(fortunes(coin, 1 / 20, 200, 300, 1)[:, -1]) > 2
    assert np.median(fortunes(coin, 1 / 2, 200, 300, 1)[:, -1]) < 1e-6
