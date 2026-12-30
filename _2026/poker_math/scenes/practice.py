"""Four habits, one hand for you to play, and the question we started with."""
import numpy as np
from manim import *

from domain.cards import cards
from domain.chances import OPEN_ENDED, Draw
from domain.games import BentCoin, fortunes
from domain.pricing import Bet
from domain.ranges import RANKS_HIGH_TO_LOW, Range, all_starting_hands
from scenes.odds import hand_and_board
from studio.cast import Player
from studio.mobjects import *
from studio.pictures import *
from studio.scene import NarratedScene
from studio.theme import *

#: A sensible beginner's selection: about a quarter of all hands.
WORTH_PLAYING = Range.of(
    "AA", "KK", "QQ", "JJ", "TT", "99", "88", "77", "66", "55", "44", "33", "22",
    "AK", "AQ", "AJ", "AT", "KQ", "KJ", "QJ", "A9s", "A8s", "A7s", "A6s", "A5s", "A4s", "A3s", "A2s",
    "KTs", "K9s", "QTs", "Q9s", "JTs", "J9s", "T9s", "T8s", "98s", "87s", "76s", "65s", "KTo", "QTo", "JTo", "A9o",
)


class Better(NarratedScene):
    COIN = BentCoin(0.55)

    def construct(self):
        self.chapter()
        self.fewer_hands()
        self.act_last()
        self.bet_dont_call()
        self.how_much()

    def number(self, n: int, text: str) -> VGroup:
        head = VGroup(bold(str(n), 76, GOLD), words(text, 48, CREAM)).arrange(RIGHT, buff=0.4).move_to([0, 3.35, 0])
        self.sfx("page", 0.6)
        self.play(FadeIn(head, shift=UP * 0.12), run_time=0.4)
        return head

    def fewer_hands(self):
        share = WORTH_PLAYING.share_of_all_hands
        assert 0.2 < share < 0.27, share
        with self.say("better1") as b:
            blue = Player("Blue", "thinking", 2.4).move_to([0, 0, 0])
            self.play(FadeIn(blue), run_time=0.4)
            b.until("why", 0.3)
            self.play(blue.feel("happy", (0, 0)), run_time=0.4)
        self.play(FadeOut(blue), run_time=0.3)
        cell, origin = 0.42, np.array([0, -0.7, 0])
        tiles, keep = VGroup(), []
        for hand in all_starting_hands():
            r, c = hand.grid_position
            tile = Square(cell * 0.92, stroke_width=0, fill_color=CREAM, fill_opacity=0.9).move_to(origin + np.array([(c - 6) * cell, (6 - r) * cell, 0]))
            tiles.add(tile)
            keep.append(hand in WORTH_PLAYING.weights)
        ranks = VGroup(*[words(r.label, 23, DUST).move_to(origin + np.array([(i - 6) * cell, 6.75 * cell, 0])) for i, r in enumerate(RANKS_HIGH_TO_LOW)],
                       *[words(r.label, 23, DUST).move_to(origin + np.array([-6.8 * cell, (6 - i) * cell, 0])) for i, r in enumerate(RANKS_HIGH_TO_LOW)])
        with self.say("better2", gap=0.6) as b:
            b.until("one", 0.1)
            self.number(1, "play fewer hands")
            self.play(LaggedStart(*[FadeIn(t, scale=0.6) for t in tiles], lag_ratio=0.006), FadeIn(ranks), run_time=1.1)
            b.until("four", 0.8)
            self.sfx("sweep", 0.8)
            self.play(LaggedStart(*[t.animate.set_fill(FAINT, 0.35).scale(0.8) for t, k in zip(tiles, keep) if not k], lag_ratio=0.01), run_time=1.3)
            b.until("strong", 0.6)
            strong, weak = card_row("As Kh", 1.7).move_to([5.0, -0.4, 0]), card_row("8d 3s", 1.7).move_to([-5.0, -0.4, 0])
            self.play(*[t.animate.set_fill(GOLD, 1) for t, k in zip(tiles, keep) if k], FadeIn(strong, shift=LEFT * 0.3), run_time=0.6)
            self.play(FadeIn(weak), run_time=0.2)
            self.sfx("fold")
            self.play(weak.animate.shift(DOWN * 2.2 + LEFT * 0.5).rotate(0.5).set_opacity(0.2), run_time=0.5)
        self.clear_all(0.45)

    def act_last(self):
        names = ("Red", "Green", "Purple", "Blue")
        xs = (-4.9, -1.9, 1.1, 4.5)
        crew = [Player(n, "calm", 1.9, (0, 0)).move_to([x, 0.1, 0]) for n, x in zip(names, xs)]
        order = VGroup(*[words(t, 34, DUST).move_to([x, -1.4, 0]) for t, x in zip(("first", "second", "third", "last"), xs)])
        deeds = [chips(40, "Red", 0.55, 4), words("fold", 40, GREEN), chips(40, "Purple", 0.55, 4)]
        with self.say("better3", gap=0.7) as b:
            self.number(2, "act last")
            b.until("last", 0.0)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(p, shift=UP * 0.2), FadeIn(o)) for p, o in zip(crew, order)], lag_ratio=0.15), run_time=0.8)
            b.until("did", 3.4)
            for p, d, x, mood in zip(crew, deeds, xs, ("sly", "sad", "thinking")):
                d.move_to([x, -2.4, 0])
                self.sfx("chips" if mood != "sad" else "fold", 0.8)
                self.play(FadeIn(d, shift=DOWN * 0.3), p.feel(mood, (0, -0.6)), run_time=0.4)
            b.until("did", 0.8)
            looks = VGroup(*[pointer(crew[3].get_top() + UP * 0.05, crew[i].get_top() + UP * 0.12, BLUE, 0.5 + 0.12 * (3 - i)) for i in range(3)])
            self.play(LaggedStart(*[Create(l) for l in looks], lag_ratio=0.2), crew[3].feel("happy", (-1, -0.2)), order[3].animate.set_color(BLUE), run_time=1.0)
        self.clear_all(0.45)

    def bet_dont_call(self):
        side = lambda x, title, color: words(title, 46, color).move_to([x, 1.95, 0])
        call_door = VGroup(door("best cards", BLUE, True, 2.5).move_to([-4.7, -0.7, 0]), door("they fold", BLUE, False, 2.5).move_to([-2.4, -0.7, 0]))
        bet_door = VGroup(door("best cards", BLUE, True, 2.5).move_to([2.4, -0.7, 0]), door("they fold", BLUE, True, 2.5).move_to([4.7, -0.7, 0]))
        with self.say("better4", gap=0.7) as b:
            self.number(3, "bet more than you call")
            b.until("cards", 1.6)
            self.play(FadeIn(side(-3.55, "you call", DUST)), FadeIn(call_door, shift=UP * 0.2), run_time=0.6)
            b.until("fold", 2.2)
            self.play(FadeIn(side(3.55, "you bet", CREAM)), FadeIn(bet_door[0], shift=UP * 0.2), run_time=0.6)
            b.until("fold", 0.2)
            self.sfx("good", 0.7)
            self.play(FadeIn(bet_door[1], shift=UP * 0.2), run_time=0.5)
        self.clear_all(0.45)

    def how_much(self):
        heads = Circle(radius=0.75, stroke_color="#8C6B1F", stroke_width=6, fill_color=GOLD, fill_opacity=1).move_to([-5.0, 0.6, 0])
        coin = VGroup(heads, suit_shape(cards("As")[0].suit, 0.7, "#8C6B1F").move_to(heads))
        odds = VGroup(words("55 up", 34, BLUE), words("45 down", 34, RED)).arrange(DOWN, buff=0.12).next_to(coin, DOWN, buff=0.3)
        options = VGroup()
        for share, name, x in ((1 / 20, "a twentieth", -1.6), (1 / 2, "half", 1.6), (1, "all of it", 4.8)):
            purse = VGroup(*[Rectangle(width=1.9, height=0.128, stroke_color=BLACK, stroke_width=1.5, fill_color=GOLD if i < 20 * share - 1e-9 else FAINT, fill_opacity=1)
                             .move_to([x, -1.05 + 0.135 * (19 - i), 0]) for i in range(20)])
            options.add(VGroup(purse, words(name, 36, CREAM).next_to(purse, DOWN, buff=0.25)))
        with self.say("better5", gap=0.2) as b:
            self.number(4, "never bet too much at once")
            b.until("hundred", 2.6)
            self.play(FadeIn(coin, scale=0.7), run_time=0.4)
            self.sfx("tick")
            self.play(Rotate(coin, PI, axis=UP), FadeIn(odds), run_time=0.7)
            for mark, o in zip("abc", options):
                b.until(mark, 0.1)
                self.play(FadeIn(o, shift=UP * 0.15), run_time=0.35)
        self.pose("How much on each flip?", at=[1.6, -2.85, 0], size=42)
        self.think(6.0)
        self.clear_all(0.4)

        flips, crowd = 300, 24
        left, bottom, width, height = -5.6, -2.7, 11.2, 5.4
        low, high = -4.0, 2.0  # powers of ten
        where = lambda k, money: np.array([left + width * k / flips, bottom + height * (np.clip(np.log10(np.maximum(money, 1e-9)), low, high) - low) / (high - low), 0])
        start_line = DashedLine(where(0, 1), where(flips, 1), color=DUST, stroke_width=3)
        base = Line(where(0, 1e-4), where(flips, 1e-4), color=RED, stroke_width=4)
        t_start, t_broke = note("what you started with", 30).next_to(start_line, UP, buff=0.75).align_to(start_line, LEFT), note("broke", 34, RED).next_to(base, UP, buff=0.12).align_to(base, LEFT)

        def lives(stake, color, seed):
            out = VGroup()
            for row in fortunes(self.COIN, stake, crowd, flips, seed):
                k = np.arange(0, flips + 1, 3)
                points = np.array([where(i, row[i]) for i in k])
                floor = np.argmax(row[k] < 1e-4) if (row[k] < 1e-4).any() else len(k)
                out.add(VMobject(stroke_color=color, stroke_width=3, stroke_opacity=0.65).set_points_as_corners(points[:max(2, floor + 1)]))
            return out
        small, half = lives(1 / 20, BLUE, 5), lives(1 / 2, RED, 6)
        with self.say("better6", gap=1.0) as b:
            self.play(Create(start_line), Create(base), FadeIn(t_start), FadeIn(t_broke), run_time=0.5)
            b.until("small", 0.2)
            tag1, tag2 = bold("a twentieth", 38, BLUE).move_to([4.2, 3.2, 0]), bold("half", 38, RED).move_to([4.8, -3.2, 0])
            self.play(LaggedStart(*[Create(l, rate_func=linear) for l in small], lag_ratio=0), FadeIn(tag1), run_time=2.2)
            b.until("half", 0.1)
            self.play(LaggedStart(*[Create(l, rate_func=linear) for l in half], lag_ratio=0), FadeIn(tag2), FadeOut(t_start), run_time=max(1.8, b.left_until("broke") - 0.1))
            self.sfx("thud", 0.8)
            b.until("lose", 4.6)
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
            purse = VGroup(*[Rectangle(width=2.6, height=0.19, stroke_color=BLACK, stroke_width=1.5, fill_color=FAINT if i else GOLD, fill_opacity=1)
                             .move_to([-1.5, -1.6 + 0.2 * i, 0]) for i in range(20)])
            blue = Player("Blue", "calm", 2.2, (-0.8, 0.2)).move_to([2.4, -0.6, 0])
            self.play(FadeIn(purse), FadeIn(blue), run_time=0.5)
            top = purse[19].copy().set_fill(GOLD, 1)
            self.sfx("chips")
            self.remove(purse[19])
            self.play(purse[0].animate.set_fill(FAINT), top.animate.move_to([-1.5, 3.0, 0]).shift(RIGHT * 0.6), blue.feel("happy", (-0.8, 0.8)), run_time=0.7)
        self.clear_all()


class YourTurn(NarratedScene):
    HOLE, BOARD = "Jc Ts", "9h 8d 2s 3c"
    WIN = Draw(OPEN_ENDED, 4).chance

    def construct(self):
        self.chapter()
        mine, table, slot = hand_and_board(1.6, self.HOLE, self.BOARD)
        VGroup(mine, table, slot).center().shift(UP * 2.4)
        self.run = [table[1], table[0], mine[1], mine[0]]
        blue, red = Player("Blue", "calm", 1.7, (0.3, 1)).move_to([-5.7, 2.4, 0]), Player("Red", "calm", 1.7, (-0.3, 1)).move_to([5.7, 2.4, 0])
        self.blue, self.red = blue, red
        with self.say("turn1") as b:
            b.until("stuck", 0.2)
            self.play(FadeIn(blue), FadeIn(red), run_time=0.5)
            self.deal(*mine, *table, lag=0.08)
            b.until("decision", 0.3)
            self.play(blue.feel("thinking"), Create(slot), run_time=0.5)
        self.mine, self.table, self.slot = mine, table, slot
        self.dear()
        self.cheap()

    def slab(self, w: float, x: float, color: str, h: float = 1.3) -> VMobject:
        return RoundedRectangle(width=w, height=h, corner_radius=0.07, stroke_color=BLACK, stroke_width=4, fill_color=color, fill_opacity=0.95).move_to([x, -0.35, 0])

    def dear(self):
        bet = Bet(100, 100)
        pot, theirs = self.slab(1.3, -1.3, GOLD), self.slab(1.3, 0, RED)
        t_pot, t_bet = words("100", 38, BLACK).move_to(pot), words("100", 38, BLACK).move_to(theirs)
        with self.say("turn2", gap=0.2) as b:
            b.until("pot", 0.4)
            self.play(FadeIn(pot, shift=DOWN * 0.3), FadeIn(t_pot), run_time=0.4)
            b.until("hundred", 0.3)
            self.sfx("chips", 1.0)
            self.play(FadeIn(theirs, target_position=self.red.get_center()), FadeIn(t_bet), self.red.feel("sly", (-1, -0.6)), run_time=0.5)
            b.until("call", 0.5)
            self.pose("Call or fold?", at=[0, -2.5, 0], size=50)
        self.think(9.0, Succession(Wait(3), self.blue.blink(), Wait(2.5), self.red.blink()))
        helpers = VGroup(*[mini_card(c, 0.8) for c in cards("7s 7h 7d 7c Qs Qh Qd Qc")])
        for k, c in enumerate(helpers):
            c.move_to([(-6.3 if k < 4 else -4.2) + 0.66 * (k % 2), -0.1 - 0.9 * ((k % 4) // 2), 0])
        p = pie(self.WIN, 0.75).move_to([-5.0, -2.45, 0])
        p_name = bold("1 in 6", 38, BLUE).next_to(p, RIGHT, buff=0.3)
        with self.say("turn3", gap=0.9) as b:
            self.play(*[c.animate.shift(UP * 0.18) for c in self.run], run_time=0.4)
            b.until("queen", 0.1)
            self.play(LaggedStart(*[FadeIn(c, scale=0.7) for c in [*helpers[4:], *helpers[:4]]], lag_ratio=0.12), run_time=1.0)
            b.until("six", 0.5)
            self.play(FadeIn(p, scale=0.8), FadeIn(p_name), run_time=0.4)
            b.until("three", 1.2)
            yours = self.slab(1.3, 1.3, BLUE)
            self.sfx("block")
            self.play(FadeIn(yours, shift=DOWN * 0.3), run_time=0.4)
            q = pie(bet.price, 0.75).move_to([2.8 + 0.6, -2.45, 0])
            q[1].set_fill(GOLD)
            q_name = bold("1 in 3", 38, GOLD).next_to(q, RIGHT, buff=0.3)
            link = note("you need", 30, GOLD).next_to(q, UP, buff=0.15)
            self.play(FadeIn(q, scale=0.8), FadeIn(q_name), FadeIn(link), run_time=0.4)
            b.until("fold", 0.15)
            self.sfx("fold")
            verdict = bold("fold", 60, RED).move_to([0, -2.45, 0])
            self.play(FadeIn(verdict), self.blue.feel("calm", (0, 0)), run_time=0.4)
        self.play(FadeOut(VGroup(pot, theirs, yours, t_pot, t_bet, q, q_name, link, verdict, helpers, p, p_name)), *[c.animate.shift(DOWN * 0.18) for c in self.run],
                  self.blue.feel("thinking"), self.red.feel("calm", (-0.3, 1)), run_time=0.5)
        self.win_pie = VGroup(p, p_name)

    def cheap(self):
        bet = Bet(100, 20)
        w, x0 = 0.72, -2.16
        fifths = VGroup(*[self.slab(w, x0 + i * w, GOLD) for i in range(5)])
        whole = self.slab(5 * w, x0 + 2 * w, GOLD)
        t_pot = words("100", 38, BLACK).move_to(whole)
        theirs = self.slab(w, x0 + 5 * w, RED)
        t_bet = words("20", 34, BLACK).move_to(theirs)
        with self.say("turn4", gap=0.2) as b:
            self.play(FadeIn(whole, shift=DOWN * 0.3), FadeIn(t_pot), run_time=0.4)
            b.until("twenty", 0.3)
            self.sfx("chips", 0.7)
            self.play(FadeIn(theirs, target_position=self.red.get_center()), FadeIn(t_bet), run_time=0.5)
            b.until("do", 0.5)
            self.pose("Call or fold?", at=[0, -2.5, 0], size=50)
        self.think(8.0, Succession(Wait(3), self.red.blink(), Wait(2.5), self.blue.blink()))
        with self.say("turn5", gap=1.2) as b:
            self.remove(whole), self.add(fifths)
            yours = self.slab(w, x0 + 6 * w, BLUE)
            self.sfx("block")
            self.play(FadeOut(t_pot), FadeOut(t_bet), FadeIn(yours, shift=DOWN * 0.3), run_time=0.5)
            b.until("seven", 0.9)
            count = VGroup(*[words(str(i + 1), 32, BLACK).move_to(s) for i, s in enumerate([*fifths, theirs, yours])])
            self.play(LaggedStart(*[FadeIn(c) for c in count], lag_ratio=0.2), run_time=0.6)
            q = pie(bet.price, 0.75).move_to([3.4, -2.45, 0])
            q[1].set_fill(GOLD)
            self.play(FadeIn(q, scale=0.8), FadeIn(bold("1 in 7", 38, GOLD).next_to(q, RIGHT, buff=0.3)), FadeIn(note("you need", 30, GOLD).next_to(q, UP, buff=0.15)), run_time=0.4)
            b.until("six", 0.6)
            self.play(FadeIn(self.win_pie), run_time=0.4)
            b.until("call", 0.1)
            self.sfx("good")
            self.play(FadeIn(bold("call", 60, GREEN).move_to([0, -2.45, 0])), self.blue.feel("happy", (0, 0)), run_time=0.4)
        self.clear_all()


class Ending(NarratedScene):
    def construct(self):
        self.wait(0.3)
        self.same_cards()
        self.three_questions()
        self.again()

    def same_cards(self):
        """Four people's share of good cards, evening out as the hands go by."""
        names, xs = ("Red", "Green", "Blue", "Purple"), (-4.8, -1.6, 1.6, 4.8)
        crew = [Player(n, "calm", 1.5, (0, 0.6)).move_to([x, -2.4, 0]) for n, x in zip(names, xs)]
        rng = np.random.default_rng(12)
        hands = 3000
        luck = rng.random((4, hands)).cumsum(axis=1) / np.arange(1, hands + 1)
        shade = {"Red": RED, "Green": GREEN, "Blue": BLUE, "Purple": PURPLE}
        bars = VGroup(*[Rectangle(width=1.5, height=1, stroke_width=0, fill_color=shade[n], fill_opacity=0.9) for n in names])

        def level(group, a):
            k = int(round(10 ** (a * np.log10(hands)))) - 1
            for bar, x, value in zip(group, xs, luck[:, max(0, min(k, hands - 1))]):
                bar.stretch_to_fit_height(max(0.05, 6.0 * value)).move_to([x, -1.4, 0], aligned_edge=DOWN)
            return group
        level(bars, 0)
        with self.say("end1", gap=0.7) as b:
            b.until("really", 0.3)
            self.play(*[FadeIn(p) for p in crew], run_time=0.5)
            b.until("enough", 1.2)
            title = note("how good your cards have been, on average", 32).move_to([0, 3.35, 0])
            self.play(*[GrowFromEdge(r, DOWN) for r in bars], FadeIn(title), run_time=0.6)
            self.play(UpdateFromAlphaFunc(bars, level), rate_func=linear, run_time=max(2.6, b.left - 0.1))
        self.clear_all(0.5)

    def three_questions(self):
        blue = Player("Blue", "thinking", 2.0, (0, 1)).move_to([0, -2.4, 0])
        rng = np.random.default_rng(4)
        spots = rng.normal(0, 0.42, (90, 2))
        cloud = VGroup(*[Dot(np.array([x - 4.6, y + 1.3, 0]), radius=0.05, color=GOLD if i % 7 == 0 else CREAM) for i, (x, y) in enumerate(spots)])
        often = pie(1 / 5, 1.0).move_to([0, 1.3, 0])
        price = VGroup(*[block(0.8, c) for c in (GOLD, RED, BLUE)]).arrange(RIGHT, buff=0).move_to([4.6, 1.3, 0])
        labels = VGroup(*[words(t, 31, CREAM).move_to([x, -0.35, 0]) for t, x in (("What could they have?", -4.6), ("How often will I win?", 0), ("What am I paying?", 4.6))])
        with self.say("end2", gap=0.8) as b:
            self.play(FadeIn(blue), run_time=0.5)
            for mark, picture, label in zip(("have", "win", "paying"), (cloud, often, price), labels):
                b.until(mark, 0.8)
                self.sfx("tick", 0.6)
                self.play(FadeIn(picture, scale=0.85), FadeIn(label), run_time=0.5)
        self.play(FadeOut(VGroup(cloud, often, price, labels)), run_time=0.5)
        self.blue = blue

    def again(self):
        blue = self.blue
        mine, table, slot = hand_and_board(1.5)
        VGroup(mine, table, slot).center().shift(UP * 1.0)
        river = CardMob("7c", 1.5).move_to(slot)
        with self.say("end3", gap=0.4) as b:
            self.deal(*mine, *table, lag=0.06)
            self.play(Create(slot), blue.feel("happy", (0.6, 1)), run_time=0.5)
            b.until("come", 0.3)
            self.sfx("card")
            self.play(FadeIn(river, shift=DOWN * 0.4), run_time=0.4)
            self.play(blue.feel("sad"), run_time=0.35)
            b.until("again", 1.3)
            self.play(blue.feel("calm", (0, 0)), run_time=0.4)
            self.sfx("fold")
            self.play(VGroup(mine, table, slot, river).animate.shift(UP * 4), run_time=0.5)
        fresh = card_row("?? ??", 1.7).move_to([0, 0.5, 0])
        self.deal(*fresh, lag=0.2)
        self.play(blue.feel("thinking", (0, 1)), run_time=0.4)
        self.wait(1.2)
        self.play(blue.blink())
        self.play(blue.feel("happy", (0, 0)), run_time=0.4)
        self.wait(1.4)
        self.clear_all(1.6)
        self.wait(1.2)
