"""Luck against skill, how often you win, and whether it's worth the money."""
import numpy as np
from manim import *

from domain.cards import Rank, Suit, cards, unseen
from domain.chances import FLUSH_DRAW, OPEN_ENDED, Draw
from domain.games import careers
from domain.pricing import Bet
from studio.cast import Player
from studio.mobjects import *
from studio.pictures import *
from studio.scene import NarratedScene
from studio.theme import *

HOLE, BOARD = "6h 5h", "Kh 9h 2c Js"
FLUSH = Draw(FLUSH_DRAW, 4)
CHEAP, DEAR = Bet(100, 25), Bet(100, 50)


class Luck(NarratedScene):
    EDGE, EACH = 0.01, 100
    HANDS = np.unique(np.round(np.logspace(1, 5, 121)).astype(int))

    def construct(self):
        self.chapter()
        good, bad = careers(self.EDGE, self.EACH, self.HANDS, 3), careers(-self.EDGE, self.EACH, self.HANDS, 8)
        self.results = np.concatenate([good, bad]) / np.sqrt(self.HANDS) * 0.52  # the view zooms out as swings grow
        rng = np.random.default_rng(5)
        self.xs = rng.permutation(np.linspace(-4.5, 6.3, 2 * self.EACH))
        self.crowd()
        self.apart()
        self.nights()
        self.decisions()

    def place(self, dots, column: float):
        """Put the crowd where it stands after (fractional) checkpoint `column`."""
        i = min(int(column), len(self.HANDS) - 1)
        j, u = min(i + 1, len(self.HANDS) - 1), column - i
        ys = self.results[:, i] * (1 - u) + self.results[:, j] * u
        for d, x, y in zip(dots, self.xs, ys):
            d.move_to([x, y - 0.2, 0])
        return dots

    def color_of(self, i: int) -> str:
        return BLUE if i < self.EACH else RED

    def crowd(self):
        dots = self.dots = VGroup(*[Dot(radius=0.075, color=CREAM) for _ in self.xs])
        for i, d in enumerate(dots):  # a crowd, before anyone has played
            d.move_to([(i % 20 - 9.5) * 0.36, (i // 20 - 4.5) * 0.36 - 0.2, 0])
        zero = self.zero = DashedLine([-6.7, -0.2, 0], [6.6, -0.2, 0], color=DUST, stroke_width=3)
        up, down = note("winning", 32).move_to([-6.7, 0.35, 0], aligned_edge=LEFT), note("losing", 32).move_to([-6.7, -0.75, 0], aligned_edge=LEFT)
        self.sides = VGroup(up, down)
        self.count = VGroup(words("10", 54, CREAM), note("hands each", 32)).arrange(RIGHT, buff=0.25, aligned_edge=DOWN).move_to([0, 3.2, 0])
        with self.say("luck1") as b:
            b.until("people", 0.4)
            self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in dots], lag_ratio=0.01), run_time=1.6)
            b.until("ten", 0.2)
            self.play(FadeIn(self.count), Create(zero), run_time=0.6)
            b.until("up", 0.5)
            target = self.place(dots.copy(), 0)
            self.play(LaggedStart(*[d.animate.move_to(t) for d, t in zip(dots, target)], lag_ratio=0.004), FadeIn(self.sides), run_time=1.6)
        with self.say("luck2", gap=0.2) as b:
            self.pose("Can you spot the good players?", at=UP * 3.0, size=42)
            self.remove(self.count)
        self.think(5.0)
        with self.say("luck3") as b:
            self.play(FadeIn(self.count), run_time=0.2)
            b.until("answer", 0.1)
            self.play(LaggedStart(*[d.animate.set_color(self.color_of(i)) for i, d in enumerate(dots)], lag_ratio=0.004), run_time=1.1)
            b.until("mixed", 0.3)
            self.play(LaggedStart(*[Indicate(d, 1.6, color=None) for d in dots[::4]], lag_ratio=0.03), run_time=1.3)

    def counter(self, n: int) -> VMobject:
        return words(f"{n:,}", 54, CREAM).next_to(self.count[-1], LEFT, buff=0.25).align_to(self.baseline, UP)  # digits share a top; a comma hangs below

    def apart(self):
        dots, last = self.dots, len(self.HANDS) - 1
        number = self.count[0]
        self.baseline = number.copy()
        self.count.remove(number)
        self.add(number)
        state = {"shown": 10}

        def grow(mob, a):
            c = a * last
            self.place(mob[0], c)
            n = int(self.HANDS[int(c)])
            digits = 10 ** max(0, len(str(n)) - 2)
            n = n // digits * digits
            if n != state["shown"]:
                state["shown"] = n
                mob[1].become(self.counter(n))

        with self.say("luck4", gap=1.0) as b:
            b.until("keep")
            self.play(UpdateFromAlphaFunc(VGroup(dots, number), grow), run_time=b.left_until("apart", 5.0) + 0.8, rate_func=rate_functions.ease_in_out_sine)
            self.sfx("good", 0.7)
        self.play(FadeOut(VGroup(dots, self.zero, self.sides, self.count, number)), run_time=0.5)

    def nights(self):
        """The same people, after one night and after a thousand."""
        def snapshot(hands, centre):
            column = int(np.searchsorted(self.HANDS, hands))
            group = VGroup(*[Dot(radius=0.05, color=self.color_of(i)).move_to([centre + (x - 0.9) * 0.47, y * 0.8 - 0.1, 0])
                             for i, (x, y) in enumerate(zip(self.xs, self.results[:, min(column, len(self.HANDS) - 1)]))])
            line = DashedLine([centre - 2.8, -0.1, 0], [centre + 2.8, -0.1, 0], color=DUST, stroke_width=2.5)
            return VGroup(line, group)
        night, years = snapshot(100, -3.5), snapshot(100_000, 3.5)
        t1, t2 = note("one night", 38, CREAM).move_to([-3.5, 2.9, 0]), note("a thousand nights", 38, CREAM).move_to([3.5, 2.9, 0])
        with self.say("luck5", gap=1.3) as b:
            b.until("both", 0.1)
            self.play(FadeIn(night), FadeIn(t1), run_time=0.7)
            b.until("nothing", 4.3)
            self.play(FadeIn(years), FadeIn(t2), run_time=0.7)
            b.until("nothing", 1.2)
            lucky = max(range(self.EACH, 2 * self.EACH), key=lambda i: night[1][i].get_y())
            ring = Circle(radius=0.2, color=GOLD, stroke_width=6).move_to(night[1][lucky])
            tag = note("a bad player, on a lucky night", 30, GOLD).next_to(ring, UP, buff=0.15)
            tag.set_x(max(-6.9 + tag.width / 2, min(-0.4 - tag.width / 2, tag.get_x())))
            self.play(Create(ring), FadeIn(tag), run_time=0.6)
        self.clear_all(0.5)

    def decisions(self):
        cell = lambda x, y: np.array([x, y, 0])
        xs, ys = (-1.4, 3.6), (0.75, -1.85)
        heads = VGroup(words("a good bet", 40, BLUE).move_to(cell(xs[0], 2.7)), words("a bad bet", 40, RED).move_to(cell(xs[1], 2.7)),
                       words("you won", 38, CREAM).move_to(cell(-5.3, ys[0])), words("you lost", 38, CREAM).move_to(cell(-5.3, ys[1])))
        faces = {}
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                faces[i, j] = Player("Blue", "happy" if j == 0 else "sad", 1.8).move_to(cell(x, y))
        with self.say("luck6", gap=0.8) as b:
            self.play(FadeIn(heads), run_time=0.5)
            b.until("lose", 0.3)
            self.play(FadeIn(faces[0, 1], shift=DOWN * 0.3), run_time=0.45)
            b.until("winx", 0.3)
            self.play(FadeIn(faces[1, 0], shift=UP * 0.3), run_time=0.45)
            self.play(FadeIn(faces[0, 0]), FadeIn(faces[1, 1]), run_time=0.45)
            b.until("bet", 0.8)
            column = RoundedRectangle(width=3.6, height=6.4, corner_radius=0.2, color=BLUE, stroke_width=6).move_to(cell(xs[0], 0.15))
            self.play(Create(column), VGroup(faces[1, 0], faces[1, 1], heads[1]).animate.fade(0.75), run_time=0.8)
        self.clear_all()


def hand_and_board(height: float = 1.5, hole: str = HOLE, board: str = BOARD) -> tuple[VGroup, VGroup, VMobject]:
    """The cards you can see, and the gap where the next one goes."""
    mine, table = card_row(hole, height, 0.1), card_row(board, height, 0.1)
    slot = DashedVMobject(RoundedRectangle(width=height / 1.4, height=height, corner_radius=0.1, color=GOLD, stroke_width=4), num_dashes=24)
    VGroup(mine, table, slot).arrange(RIGHT, buff=0.1)
    mine.shift(LEFT * 0.7)
    slot.shift(RIGHT * 0.0)
    return mine, table, slot


class Chance(NarratedScene):
    def construct(self):
        self.chapter()
        self.the_moment()
        self.guess()
        self.futures()
        self.shortcut()
        self.practice()

    def the_moment(self):
        self.mine, self.table, self.slot = hand_and_board(1.7)
        everything = VGroup(self.mine, self.table, self.slot).center().shift(UP * 0.6)
        frame = SurroundingRectangle(everything, color=PAPER, buff=0.5, stroke_width=22)
        blue = self.blue = Player("Blue", "thinking", 1.7, (0.2, 1)).move_to([0, -2.4, 0])
        with self.say("chance1") as b:
            flash = Rectangle(width=15, height=9, stroke_width=0, fill_color=WHITE, fill_opacity=0.75).set_z_index(30)
            self.sfx("shutter")
            self.add(self.mine, self.table, frame, flash)
            self.play(FadeOut(flash), run_time=0.5)
            b.until("come", 0.6)
            self.play(FadeOut(frame), Create(self.slot), FadeIn(blue, shift=UP * 0.3), run_time=0.7)
            ghost = lambda c: CardMob(c, 1.7).move_to(self.slot).set_opacity(0.9)
            good, bad = ghost("Ah"), ghost("7c")
            b.until("lose", 2.1)
            self.play(FadeIn(good), blue.feel("happy", (0.6, 1)), run_time=0.4)
            b.until("lose", 0.6)
            self.play(FadeOut(good), FadeIn(bad), blue.feel("sad", (0.6, 1)), run_time=0.4)
        self.play(FadeOut(bad), blue.feel("thinking"), run_time=0.35)

    def guess(self):
        self.play(VGroup(self.mine, self.table, self.slot).animate.scale(0.72).move_to([0, 2.75, 0]), FadeOut(self.blue), run_time=0.6)
        options = VGroup()
        for n, x in zip((2, 3, 5, 10), (-4.8, -1.6, 1.6, 4.8)):
            p = pie(1 / n, 1.0).move_to([x, 0.2, 0])
            options.add(VGroup(p, words(f"1 in {n}", 38).next_to(p, DOWN, buff=0.28)))
        with self.say("chance2", gap=0.2) as b:
            for mark, o in zip("abcd", options):
                b.until(mark, 0.1)
                self.sfx("tick", 0.6)
                self.play(FadeIn(o, scale=0.85), run_time=0.35)
        self.pose("How often do you win?", at=[0, -2.9, 0], size=42)
        self.think(6.0)
        self.options = options

    def futures(self):
        hidden = unseen(*cards(HOLE + " " + BOARD))
        assert len(hidden) == 46
        rng = np.random.default_rng(2)
        order = rng.permutation(46)
        deck = VGroup(*[mini_card(hidden[i], 0.98) for i in order])
        is_heart = [hidden[i].suit is Suit.HEARTS for i in order]
        for k, c in enumerate(deck):
            row, col = divmod(k, 12)
            c.move_to([(col - 5.5) * 0.95 + (0.95 if row == 3 else 0), 0.95 - row * 1.16, 0])
        with self.say("chance3", gap=0.6) as b:
            self.play(FadeOut(self.options), run_time=0.4)
            b.until("cant", 0.4)
            self.sfx("shuffle", 0.7)
            self.play(LaggedStart(*[FadeIn(c, target_position=self.slot.get_center(), scale=0.6) for c in deck], lag_ratio=0.03), run_time=1.9)
            b.until("nine", 0.3)
            glows = VGroup(*[SurroundingRectangle(c, color=BLUE, buff=0.02, corner_radius=0.1, stroke_width=6) for c, h in zip(deck, is_heart) if h])
            self.sfx("good", 0.7)
            self.play(LaggedStart(*[Create(g) for g in glows], lag_ratio=0.1), run_time=1.3)
            b.until("rest", 0.2)
            self.play(*[c.animate.set_opacity(0.42) for c, h in zip(deck, is_heart) if not h], run_time=0.5)
        hearts, others = [c for c, h in zip(deck, is_heart) if h], [c for c, h in zip(deck, is_heart) if not h]
        groups = [hearts, others[:10], others[10:19], others[19:28], others[28:]]
        assert [len(g) for g in groups] == [9, 10, 9, 9, 9]
        moves, boxes = [], VGroup()
        for g, members in enumerate(groups):
            x = (g - 2) * 2.6
            for k, c in enumerate(members):
                r, q = divmod(k, 3)
                moves.append(c.animate(path_arc=0.4).scale_to_fit_height(0.86).move_to([x + (q - 1) * 0.72, 0.75 - r * 0.96, 0]))
            boxes.add(RoundedRectangle(width=2.35, height=4.05, corner_radius=0.15, stroke_width=5, color=BLUE if g == 0 else RED).move_to([x, -0.7, 0]).set_z_index(-1))
        with self.say("chance4", gap=0.6) as b:
            self.play(FadeOut(glows), LaggedStart(*moves, lag_ratio=0.015), run_time=1.7)
            self.play(LaggedStart(*[Create(x) for x in boxes], lag_ratio=0.12), run_time=0.8)
            b.until("one", 0.1)
            self.play(boxes[0].animate.set_fill(BLUE, 0.22), run_time=0.4)
            b.until("five", 0.8)
            answer = bold("1 in 5", 52, BLUE).move_to([0, -3.35, 0])
            self.play(FadeIn(answer, shift=UP * 0.1), run_time=0.5)
        self.play(FadeOut(VGroup(*others)), FadeOut(boxes), FadeOut(answer), FadeOut(VGroup(self.mine, self.table, self.slot)), run_time=0.5)
        self.hearts = VGroup(*hearts)

    def fill(self, sheet, outs, per_card: int, start: int = 0, run_time: float = 0.22, color: str = BLUE):
        """Each out paints its squares."""
        for k, card in enumerate(outs):
            cells = sheet[start + k * per_card:start + (k + 1) * per_card]
            self.sfx("tick", 0.35)
            self.play(*[c.animate.set_fill(color, 1) for c in cells], Indicate(card, 1.12, color=None), run_time=run_time)

    def shortcut(self):
        outs = self.hearts
        self.play(LaggedStart(*[c.animate.scale_to_fit_height(1.0).move_to([-4.6 + (i % 3 - 1) * 0.95, 1.2 - (i // 3) * 1.2, 0]) for i, c in enumerate(outs)], lag_ratio=0.03), run_time=0.7)
        sheet = hundred(0.52).move_to([1.5, 0, 0])
        with self.say("chance5", gap=0.7) as b:
            b.until("outs", 0.2)
            name = words("your outs", 42, BLUE).move_to([-4.6, -2.6, 0])
            self.play(FadeIn(name), run_time=0.4)
            b.until("squares", 0.6)
            self.play(LaggedStart(*[FadeIn(s) for s in sheet], lag_ratio=0.006), run_time=0.8)
            b.until("two", 0.6)
            self.fill(sheet, outs, 2)
            b.until("eighteen", 0.1)
            total = bold("18%", 60, BLUE).next_to(sheet, RIGHT, buff=0.35).align_to(sheet, UP)
            self.play(FadeIn(total, scale=0.8), run_time=0.4)
        with self.say("chance6", gap=0.7) as b:
            twice = VGroup(*[CardMob(None, 1.1) for _ in range(2)]).arrange(RIGHT, buff=0.12).move_to([-4.6, 2.75, 0])
            self.play(FadeIn(twice, shift=DOWN * 0.2), outs.animate.shift(DOWN * 0.35), name.animate.shift(DOWN * 0.35), FadeOut(total), run_time=0.5)
            b.until("four", 0.5)
            self.fill(sheet, outs, 2, start=18, run_time=0.12, color="#2F7F97")
            self.play(FadeIn(bold("36%", 60, BLUE).move_to(total)), run_time=0.4)
        self.clear_all(0.5)

    def practice(self):
        mine, table, slot = hand_and_board(1.6, "8s 7d", "6h 5c Kd 2s")
        VGroup(mine, table, slot).center().shift(UP * 1.0)
        with self.say("chance7", gap=0.2) as b:
            self.deal(*mine, *table, lag=0.07)
            b.until("row", 0.3)
            run = [table[1], table[0], mine[1], mine[0]]
            self.play(Create(slot), LaggedStart(*[c.animate.shift(UP * 0.35) for c in run], lag_ratio=0.2), run_time=0.9)
            b.until("save", 0.2)
            self.pose("Which cards save you?", "How often will one come?", at=[0, -2.2, 0], size=42)
        self.think(8.0)
        line = VGroup(*[c.copy() for c in run])
        self.play(FadeOut(VGroup(mine, table, slot)), LaggedStart(*[c.animate.scale_to_fit_height(1.55).move_to([(i - 1.5) * 1.2 - 2.3, 1.3, 0]) for i, c in enumerate(line)], lag_ratio=0.08), run_time=0.8)
        nines = VGroup(*[mini_card(c, 0.95) for c in cards("9s 9h 9d 9c")]).arrange_in_grid(2, 2, buff=0.12).next_to(line, RIGHT, buff=0.3)
        fours = VGroup(*[mini_card(c, 0.95) for c in cards("4s 4h 4d 4c")]).arrange_in_grid(2, 2, buff=0.12).next_to(line, LEFT, buff=0.35)
        sheet = hundred(0.4).move_to([4.5, -0.6, 0])
        with self.say("chance8", gap=0.8) as b:
            b.until("nine", 0.1)
            self.play(LaggedStart(*[FadeIn(c, shift=LEFT * 0.3) for c in nines], lag_ratio=0.15), run_time=0.6)
            b.until("four", 0.1)
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.3) for c in fours], lag_ratio=0.15), run_time=0.6)
            self.play(FadeIn(sheet), run_time=0.3)
            self.fill(sheet, [*nines, *fours], 2, run_time=0.13)
            b.until("sixteen", 0.2)
            pct = bold("16%", 54, BLUE).next_to(sheet, UP, buff=0.3)
            self.play(FadeIn(pct), run_time=0.3)
            b.until("six", 0.7)
            p = pie(1 / 6, 0.95).move_to([-3.2, -1.6, 0])
            name = bold("1 in 6", 48, BLUE).next_to(p, RIGHT, buff=0.5)
            self.play(FadeIn(p, scale=0.8), FadeIn(name), run_time=0.5)
        self.clear_all()


class Price(NarratedScene):
    def construct(self):
        self.chapter()
        self.five_times()
        self.dearer()
        self.blocks()
        self.whole_decision()

    def rivers(self, xs, names: str, y: float = -3.05) -> VGroup:
        return VGroup(*[mini_card(c, 0.95).move_to([x, y, 0]) for c, x in zip(cards(names), xs)])

    def pour(self, ledger, run_time: float = 2.0):
        """Take blocks off the tower and drop them into the holes."""
        moves = [AnimationGroup(block_.animate(path_arc=0.9, rate_func=rate_functions.ease_in_out_cubic).move_to(spot)) for block_, spot in ledger.fills]
        for i in range(len(moves)):
            self.sfx("block", 0.6, delay=run_time * (0.35 + 0.6 * i / len(moves)))
        self.play(LaggedStart(*moves, lag_ratio=0.45), run_time=run_time)

    def five_times(self):
        blue = Player("Blue", "thinking", 1.8, (0.7, 0.3)).move_to([-4.9, 0.2, 0])
        mine = card_row(HOLE, 1.3).next_to(blue, DOWN, buff=0.3)
        p = pie(1 / 5, 1.2).move_to([0, 0.2, 0])
        with self.say("price1") as b:
            self.play(FadeIn(blue), FadeIn(mine), run_time=0.5)
            b.until("five", 0.7)
            self.play(FadeIn(p, scale=0.8), FadeIn(bold("1 in 5", 46, BLUE).next_to(p, DOWN, buff=0.3)), run_time=0.5)
            b.until("up", 0.2)
            self.play(blue.feel("worried"), run_time=0.4)
            b.until("pay", 1.0)
            pile = chips(100, "Pot", 0.8, 5).move_to([4.6, 0.1, 0])
            ask = words("?", 90, GOLD).next_to(pile, UP, buff=0.2)
            self.sfx("chips")
            self.play(FadeIn(pile, shift=DOWN * 0.4), FadeIn(ask), blue.feel("thinking", (1, 0.2)), run_time=0.6)
        self.clear_all(0.4)

        ledger = self.ledger = call_ledger(CHEAP, 5, ground=-1.0)
        names = "3c Td 7s Qc 3h"
        rivers = self.rivers(ledger.xs, names)
        pot = VGroup(*[block(0.62, GOLD) for _ in range(4)]).arrange(RIGHT, buff=0).move_to([-1.0, 2.6, 0])
        bet = block(0.62, RED).move_to([2.2, 2.6, 0])
        t_pot, t_bet = note("the pot: 100", 32, GOLD).next_to(pot, DOWN, buff=0.2), note("the bet: 25", 32, RED).next_to(bet, DOWN, buff=0.2)
        with self.say("price2", gap=0.5) as b:
            self.play(FadeIn(pot), FadeIn(t_pot), run_time=0.5)
            b.until("bet", 0.2)
            self.sfx("chips")
            self.play(FadeIn(bet, shift=LEFT * 0.5), FadeIn(t_bet), run_time=0.5)
            b.until("fivet", 0.2)
            backs = VGroup(*[CardMob(None, 0.95).move_to(r) for r in rivers])
            self.deal(*backs, lag=0.1)
            flat = Line(ledger.ground[0].get_start(), ledger.ground[-1].get_end(), color=DUST, stroke_width=4)
            self.play(Create(flat), run_time=0.4)
            b.until("miss", 0.3)
            self.remove(flat), self.add(ledger.ground)
            for i in range(4):
                self.sfx("thud", 0.6)
                self.play(FadeOut(backs[i]), FadeIn(rivers[i]), GrowFromEdge(ledger.holes[i], UP), run_time=0.36)
            each = self.each = note("−25", 32, RED).next_to(ledger.holes[0], LEFT, buff=0.18)
            self.play(FadeIn(each), run_time=0.25)
            b.until("hit", 0.3)
            self.sfx("good", 0.8)
            glow = SurroundingRectangle(rivers[4], color=BLUE, buff=0.03, corner_radius=0.1, stroke_width=6)
            self.play(FadeOut(backs[4]), FadeIn(rivers[4]), Create(glow), run_time=0.4)
            b.until("hundred", 0.2)
            self.play(LaggedStart(*[TransformFromCopy(a, z) for a, z in zip(pot, ledger.tower[:4])], lag_ratio=0.15), run_time=0.9)
            self.play(TransformFromCopy(bet, ledger.tower[4]), run_time=0.5)
        with self.say("price3", gap=0.2) as b:
            self.play(FadeOut(VGroup(pot, bet, t_pot, t_bet)), run_time=0.4)
            b.until("it", 1.1)
            self.pose("Making money,", "or losing it?", at=[-2.6, 2.2, 0], size=44)
        self.think(6.0)
        with self.say("price4", gap=0.8) as b:
            b.until("won", 0.1)
            self.pour(ledger, b.left_until("left", 1.6) - 0.2)
            b.until("left", 0.1)
            extra = ledger.left_over
            box = SurroundingRectangle(extra, color=GREEN, buff=0.08, corner_radius=0.08, stroke_width=7)
            tag = bold("+25", 48, GREEN).next_to(box, UP, buff=0.2)
            self.sfx("good")
            self.play(Create(box), FadeIn(tag), run_time=0.5)
            b.until("still", 0.2)
            blue = Player("Blue", "happy", 1.9, (0.6, -0.5)).move_to([-2.0, 1.3, 0])
            self.play(FadeIn(blue, shift=UP * 0.3), run_time=0.5)
        self.play(FadeOut(VGroup(ledger, box, tag, blue, ledger.ground, each)), run_time=0.45)

    def dearer(self):
        ledger = call_ledger(DEAR, 5, ground=-1.0)
        with self.say("price5", gap=0.2) as b:
            self.play(FadeIn(ledger.ground), run_time=0.3)
            b.until("fifty", 0.3)
            self.sfx("thud", 0.8)
            self.play(*[GrowFromEdge(h, UP) for h in ledger.holes], FadeIn(note("−50", 32, RED).next_to(ledger.holes[0], LEFT, buff=0.18)), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(t, shift=DOWN * 0.3) for t in ledger.tower], lag_ratio=0.12), run_time=0.7)
            self.pose("Still a good call?", at=[-2.6, 2.2, 0], size=46)
        self.think(6.0)
        with self.say("price6", gap=0.8) as b:
            b.until("bigger", 0.3)
            self.play(Indicate(ledger.tower, 1.06, color=None), run_time=0.6)
            b.until("deep", 0.3)
            self.play(*[Indicate(h, 1.08, color=None) for h in ledger.holes], run_time=0.6)
            self.pour(ledger, 1.7)
            b.until("out", 0.1)
            gaps = ledger.unfilled
            tag = bold("−50", 48, RED).next_to(gaps, UP, buff=0.75)
            assert len(gaps) == 2
            self.sfx("thud")
            self.play(FadeIn(gaps, scale=0.8), FadeIn(tag), run_time=0.45)
            blue = Player("Blue", "worried", 1.9, (0.6, -0.6)).move_to([-3.6, 1.6, 0])
            self.play(FadeIn(blue, shift=UP * 0.3), run_time=0.4)
            b.until("price", 1.2)
            self.play(blue.feel("calm", (0, 0)), run_time=0.4)
            fold = bold("fold", 54, BLUE).next_to(blue, RIGHT, buff=0.4)
            b.until("price", -1.0)
            self.sfx("fold")
            self.play(FadeIn(fold, shift=RIGHT * 0.2), run_time=0.4)
        self.clear_all(0.5)

    def blocks(self):
        S, y = 1.75, 0.55
        slab = lambda w, c, x: RoundedRectangle(width=w, height=S, corner_radius=0.08, stroke_color=BLACK, stroke_width=4, fill_color=c, fill_opacity=0.95).move_to([x, y, 0])
        label = lambda t, m, c: words(t, 29, c).next_to(m, DOWN, buff=0.25)
        pot, bet, you = slab(S, GOLD, -S - 1.6), slab(S, RED, -1.6), slab(S, BLUE, S - 1.6)
        with self.say("price7", gap=0.7) as b:
            b.until("size", 2.4)
            self.sfx("block")
            self.play(FadeIn(pot, shift=DOWN * 0.4), FadeIn(label("pot", pot, GOLD)), run_time=0.4)
            b.until("size", -0.9)
            self.sfx("block")
            self.play(FadeIn(bet, shift=DOWN * 0.4), FadeIn(label("their bet", bet, RED)), run_time=0.4)
            b.until("third", 0.2)
            self.sfx("block")
            self.play(FadeIn(you, shift=DOWN * 0.4), FadeIn(label("your call", you, BLUE)), run_time=0.4)
            b.until("three", 0.6)
            p = pie(1 / 3, 1.05).move_to([4.6, y, 0])
            self.play(Indicate(you, 1.08, color=None), FadeIn(p, scale=0.8), FadeIn(bold("1 in 3", 44, BLUE).next_to(p, DOWN, buff=0.3)), run_time=0.7)
        labels = [m for m in self.mobjects if m not in (pot, bet, you)]
        with self.say("price8", gap=0.2) as b:
            self.play(*[FadeOut(m) for m in labels], FadeOut(you), run_time=0.4)
            b.until("half", 0.2)
            half = slab(S / 2, RED, pot.get_right()[0] + S / 4)
            self.play(Transform(bet, half), run_time=0.6)
            self.pose("They bet half the pot.", "How often must you win?", at=[0.4, -2.3, 0], size=42)
        self.think(6.0)
        with self.say("price9", gap=0.7) as b:
            b.until("two", 0.1)
            a, z = slab(S / 2, GOLD, pot.get_center()[0] - S / 4 - 0.12), slab(S / 2, GOLD, pot.get_center()[0] + S / 4 - 0.04)
            self.sfx("block")
            self.remove(pot), self.add(a, z)
            self.play(a.animate.shift(LEFT * 0.14), bet.animate.shift(RIGHT * 0.1), run_time=0.4)
            b.until("yours", 0.2)
            you = slab(S / 2, BLUE, bet.get_right()[0] + S / 4 + 0.08)
            self.sfx("block")
            self.play(FadeIn(you, shift=DOWN * 0.4), run_time=0.4)
            b.until("four", 0.5)
            p = pie(1 / 4, 1.05).move_to([4.6, y, 0])
            count = VGroup(*[words(str(i + 1), 34, CREAM).next_to(m, DOWN, buff=0.25) for i, m in enumerate((a, z, bet, you))])
            self.play(LaggedStart(*[FadeIn(c) for c in count], lag_ratio=0.3), FadeIn(p, scale=0.8), FadeIn(bold("1 in 4", 44, BLUE).next_to(p, DOWN, buff=0.3)), run_time=0.8)
        self.clear_all(0.5)

    def whole_decision(self):
        cheap, dear = Comparison(FLUSH.chance, CHEAP.price), Comparison(FLUSH.chance, DEAR.price)
        VGroup(cheap, dear).shift(UP * 0.4)
        blue = Player("Blue", "thinking", 1.6, (0.3, 1)).move_to([-3.6, -2.5, 0])
        with self.say("price10", gap=1.0) as b:
            self.play(FadeIn(cheap.tracks), FadeIn(blue), run_time=0.5)
            b.until("often", 0.2)
            self.play(GrowFromEdge(cheap.win, LEFT), FadeIn(cheap.names[0]), run_time=0.7)
            b.until("paying", 0.4)
            self.play(GrowFromEdge(cheap.price, LEFT), FadeIn(cheap.names[1]), Create(cheap.line), run_time=0.8)
            b.until("call", 0.2)
            call = bold("call", 58, GREEN).next_to(blue, RIGHT, buff=0.5)
            self.sfx("good", 0.8)
            self.play(FadeIn(call), blue.feel("happy"), run_time=0.4)
        fold = bold("fold", 58, RED).move_to(call, aligned_edge=LEFT)
        self.play(Transform(cheap.price, dear.price), Transform(cheap.line, dear.line), cheap.names[1].animate.move_to(dear.names[1]), run_time=0.9)
        self.sfx("fold")
        self.play(FadeOut(call, shift=UP * 0.2), FadeIn(fold, shift=UP * 0.2), blue.feel("calm", (0, 0)), run_time=0.4)
        self.wait(1.0)
        self.clear_all()
