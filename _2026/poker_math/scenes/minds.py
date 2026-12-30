"""The other player: bluffing, balance, and working out what they could have."""
import numpy as np
from manim import *

from domain.cards import cards
from domain.games import RiverGame
from domain.pricing import Bet
from domain.ranges import RANKS_HIGH_TO_LOW, Range, StartingHand, all_starting_hands
from studio.cast import Player
from studio.mobjects import *
from studio.pictures import *
from studio.scene import NarratedScene
from studio.theme import *


class Bluff(NarratedScene):
    BLUFF = Bet(100, 50)

    def construct(self):
        self.chapter()
        self.reds_seat()
        self.how_often()
        self.with_a_backup()

    def reds_seat(self):
        red = Player("Red", "calm", 2.0, (0.2, 1)).move_to([-4.6, -2.3, 0])
        aces = card_row("As Ac", 1.75).move_to([-2.0, -2.45, 0])
        blue = Player("Blue", "calm", 2.0, (-0.2, -1)).move_to([4.2, 2.3, 0])
        backs = card_row("?? ??", 1.35).move_to([1.9, 2.3, 0])
        junk = card_row("7s 2d", 1.35).move_to(backs)
        board = card_row("Kh Jh 9h 6h 4c", 1.5, 0.12).move_to([-0.6, 0.15, 0])
        with self.say("bluff1") as b:
            self.play(FadeIn(blue), FadeIn(junk), FadeIn(red), FadeIn(aces), run_time=0.6)
            b.until("seat", 0.7)
            self.sfx("card")
            self.play(FadeOut(junk), FadeIn(backs), red.animate.scale(1.12), aces.animate.scale(1.06), run_time=0.6)
        bets = VGroup()
        with self.say("bluff2") as b:
            self.deal(*board, lag=0.08)
            b.until("hearts", 0.2)
            glow = VGroup(*[SurroundingRectangle(c, color=GOLD, buff=0.02, corner_radius=0.09, stroke_width=6) for c in board[:4]])
            self.play(LaggedStart(*[Create(g) for g in glow], lag_ratio=0.15), run_time=0.8)
            b.until("way", 1.6)
            for i, amount in enumerate((15, 30)):
                pile = chips(amount, "Blue", 0.5, 3).move_to([3.5 + 0.35 * i, 0.75 - 0.6 * i, 0])
                self.sfx("chips", 0.6 + 0.15 * i, 0.2)
                self.play(FadeIn(pile, target_position=blue.get_center()), run_time=0.45)
                bets.add(pile)
            b.until("big", 0.4)
            pile = chips(200, "Blue", 0.55, 8).move_to([4.7, -1.1, 0])
            self.sfx("chips", 1.1, 0.25)
            self.play(FadeIn(pile, target_position=blue.get_center()), red.feel("worried", (1, 1)), blue.feel("sly", (-0.4, -1)), run_time=0.6)
            bets.add(pile)
        with self.say("bluff3", gap=0.2) as b:
            b.until("has", 0.8)
            self.pose("What does Blue have?", at=[3.3, -3.0, 0], size=38)
            self.play(red.feel("thinking"), run_time=0.3)
        self.think(6.0, Succession(Wait(2), red.blink(), Wait(1.5), blue.blink()))
        bubble = thought(3.3, 1.9, red.get_top()).move_to([-4.7, 1.9, 0])
        maybe = card_row("Ah ??", 1.15).move_to(bubble)
        with self.say("bluff4", gap=0.7) as b:
            b.until("heart", 0.2)
            self.play(FadeIn(bubble, scale=0.7), FadeIn(bubble.tail()), FadeIn(maybe, scale=0.7), red.feel("worried", (0, 1)), run_time=0.5)
            b.until("heart", -0.9)
            self.sfx("card")
            self.play(FadeOut(backs), FadeIn(junk), run_time=0.4)
            b.until("story", 0.5)
            path = VMobject(color=GOLD, stroke_width=6).set_points_smoothly([blue.get_bottom() + DOWN * 0.05 + LEFT * 0.6, *[p.get_center() for p in bets]])
            self.play(ShowPassingFlash(path.set_z_index(6), time_width=0.6), LaggedStart(*[Indicate(p, 1.25, color=None) for p in bets], lag_ratio=0.35), run_time=1.6)
            b.until("move", -0.2)
            self.play(Indicate(bubble, 1.08, color=None), Indicate(maybe, 1.08, color=None), run_time=0.8)
        self.clear_all(0.5)

    def how_often(self):
        ledger = bluff_ledger(self.BLUFF, 3, ground=-1.1, size=0.72, pitch=2.5)
        faces = VGroup(*[Player("Red", "thinking", 1.35).move_to([x, 2.2, 0]) for x in ledger.xs])
        flat = Line(ledger.ground[0].get_start(), ledger.ground[-1].get_end(), color=DUST, stroke_width=4)
        with self.say("bluff5", gap=0.2) as b:
            blue = Player("Blue", "sly", 1.8, (1, 0)).move_to([-5.6, -0.2, 0])
            self.play(FadeIn(blue), FadeIn(chips(50, "Blue", 0.6).next_to(blue, DOWN, buff=0.25)), Create(flat), run_time=0.6)
            b.until("tries", 0.3)
            self.play(LaggedStart(*[FadeIn(f, shift=DOWN * 0.2) for f in faces], lag_ratio=0.25), run_time=0.8)
            b.until("tries", -1.4)
            self.pose("How many must fold?", at=[0, -2.85, 0], size=44)
        self.think(6.0, Succession(Wait(1.4), faces[0].blink(), Wait(0.7), faces[2].blink(), Wait(0.6), faces[1].blink()))
        with self.say("bluff6", gap=0.8) as b:
            b.until("once", 0.05)
            self.play(Indicate(faces[2], 1.15, color=None), run_time=0.5)
            b.until("once", -0.7)
            self.remove(flat), self.add(ledger.ground)
            for i in range(2):
                self.sfx("thud", 0.7)
                word = words("call", 34, RED).next_to(faces[i], DOWN, buff=0.15)
                self.play(faces[i].feel("happy"), FadeIn(word), GrowFromEdge(ledger.holes[i], UP),
                          FadeIn(note("−50", 32, RED).next_to(ledger.holes[i], LEFT, buff=0.18)), run_time=0.45)
            b.until("fold", 0.1)
            self.sfx("fold")
            word = words("fold", 34, BLUE).next_to(faces[2], RIGHT, buff=0.2)
            self.play(faces[2].feel("sad"), FadeIn(word), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(t, shift=DOWN * 0.3) for t in ledger.tower], lag_ratio=0.15), run_time=0.6)
            b.until("exactly", 1.3)
            for i in range(4):
                self.sfx("block", 0.6, delay=0.5 + 0.25 * i)
            self.play(LaggedStart(*[t.animate(path_arc=0.8).move_to(z) for t, z in ledger.fills], lag_ratio=0.35), run_time=1.5)
            assert not len(ledger.left_over) and not len(ledger.unfilled)
            self.play(blue.feel("happy"), run_time=0.3)
            b.until("nothing", 0.6)
            p = pie(1 / 3, 0.85).move_to([5.6, -1.4, 0])
            self.play(FadeIn(p, scale=0.8), FadeIn(bold("1 in 3", 40, BLUE).next_to(p, DOWN, buff=0.25)), run_time=0.5)
        self.clear_all(0.5)

    def with_a_backup(self):
        blue = Player("Blue", "sly", 1.9, (1, 0.2)).move_to([-5.0, 0.4, 0])
        mine = card_row("6h 5h", 1.5).next_to(blue, DOWN, buff=0.3)
        fork = VGroup(Line([-3.6, 0, 0], [-1.4, 0, 0]), Line([-1.4, 0, 0], [0.6, 1.6, 0]), Line([-1.4, 0, 0], [0.6, -1.6, 0])).set_stroke(DUST, 6)
        bet = VGroup(chips(50, "Blue", 0.55), note("bet", 34, BLUE)).arrange(DOWN, buff=0.15).move_to([-2.5, 0.65, 0])
        fold = VGroup(Player("Red", "sad", 1.4), words("they fold", 38, CREAM), tick(0.5)).arrange(RIGHT, buff=0.4).move_to([3.4, 1.8, 0])
        call = VGroup(Player("Red", "happy", 1.4), words("they call", 38, CREAM), pie(1 / 5, 0.6)).arrange(RIGHT, buff=0.4).move_to([3.4, -1.7, 0])
        with self.say("bluff7", gap=0.9) as b:
            self.play(FadeIn(blue), run_time=0.4)
            b.until("hearts", 0.6)
            self.deal(*mine)
            b.until("hearts", -0.4)
            self.sfx("chips")
            self.play(FadeIn(bet, shift=RIGHT * 0.4), Create(fork[0]), run_time=0.45)
            self.play(Create(fork[1]), FadeIn(fold), run_time=0.5)
            b.until("there", 1.3)
            self.play(Create(fork[2]), FadeIn(call), blue.feel("happy", (1, 0)), run_time=0.5)
        self.clear_all()


class Balance(NarratedScene):
    GAME = RiverGame(Bet(100, 100))
    SIDE = 5.6

    def construct(self):
        self.chapter()
        self.chase()
        self.map()

    def at(self, bluff: float, call: float) -> np.ndarray:
        """A pair of habits, as a place on the map."""
        return np.array([(bluff - 0.5) * self.SIDE - 2.2, (call - 0.5) * self.SIDE + 0.1, 0])

    def step(self, state, dt: float):
        a = np.array(self.GAME.pressure(*state))
        b = np.array(self.GAME.pressure(*(state + a * dt / 2)))
        return state + b * dt

    def orbit(self, start, seconds: float, speed: float = 5.0, rate: int = 60) -> np.ndarray:
        path = [np.array(start, dtype=float)]
        for _ in range(int(seconds * rate)):
            path.append(self.step(path[-1], speed / rate))
        return np.array(path)

    def chase(self):
        blue, red = Player("Blue", "sly", 1.9, (1, 0)).move_to([-4.3, 0.0, 0]), Player("Red", "calm", 1.9, (-1, 0)).move_to([4.3, 0.0, 0])
        def dial(x, color, name):
            track = RoundedRectangle(width=0.5, height=3.6, corner_radius=0.12, stroke_color=FAINT, stroke_width=3, fill_color=SHADE, fill_opacity=1).move_to([x, 0.0, 0])
            level = Rectangle(width=0.42, height=1, stroke_width=0, fill_color=color, fill_opacity=1)
            return track, level, note(name, 32, color).next_to(track, DOWN, buff=0.25)
        b_track, b_level, b_name = dial(-1.7, BLUE, "how often Blue bluffs")
        r_track, r_level, r_name = dial(1.7, RED, "how often Red calls")
        b_name.shift(LEFT * 0.75), r_name.shift(RIGHT * 0.75)
        def fill(level, track, share):
            h = 3.5 * share
            level.stretch_to_fit_height(max(h, 0.02)).move_to([track.get_x(), track.get_bottom()[1] + 0.05 + h / 2, 0])
            return level
        fill(b_level, b_track, 0.92), fill(r_level, r_track, 0.35)
        with self.say("balance1", gap=0.2) as b:
            self.play(FadeIn(blue), FadeIn(red), run_time=0.4)
            b.until("time", 0.7)
            self.pose("Why not bluff every time?", at=UP * 3.05, size=44)
            self.play(FadeIn(VGroup(b_track, b_name, b_level)), run_time=0.4)
        self.think(5.0, Succession(Wait(1.5), blue.blink(), Wait(1), red.blink()))
        def go(level, track, share, **kw):
            return level.animate(**kw).stretch_to_fit_height(3.5 * share).move_to([track.get_x(), track.get_bottom()[1] + 0.05 + 3.5 * share / 2, 0])
        with self.say("balance2", gap=0.6) as b:
            b.until("notice", 0.3)
            self.play(red.feel("thinking", (-1, 0.1)), FadeIn(VGroup(r_track, r_name, r_level)), run_time=0.5)
            b.until("calling", 0.6)
            self.play(go(r_level, r_track, 0.92), red.feel("sly", (-1, 0)), run_time=0.8)
            b.until("calling", -0.5)
            self.play(go(b_level, b_track, 0.1), blue.feel("worried", (1, 0)), run_time=0.8)
            b.until("folding", 0.7)
            self.play(go(r_level, r_track, 0.1), red.feel("calm", (-1, 0)), run_time=0.8)
            b.until("again", 0.9)
            self.play(go(b_level, b_track, 0.92), blue.feel("sly", (1, 0)), run_time=0.8)
        self.clear_all(0.5)

    def map(self):
        square = Square(self.SIDE, stroke_color=DUST, stroke_width=3).move_to(self.at(0.5, 0.5))
        x_name = note("how often you bluff", 32, BLUE).next_to(square, DOWN, buff=0.2)
        y_name = note("how often they call", 32, RED).rotate(PI / 2).next_to(square, LEFT, buff=0.2)
        arrows = VGroup()
        for i in range(9):
            for j in range(9):
                p, q = (i + 0.5) / 9, (j + 0.5) / 9
                d = np.array([*self.GAME.pressure(p, q), 0])
                size = np.linalg.norm(d)
                if size < 0.012:
                    continue
                v = d / size * (0.2 + 0.26 * min(1, size / 0.13))
                arrows.add(Arrow(self.at(p, q) - v / 2, self.at(p, q) + v / 2, buff=0, stroke_width=3.5, tip_length=0.12, max_tip_length_to_length_ratio=0.5,
                                 color=interpolate_color(ManimColor(FAINT), ManimColor(CREAM), min(1, 0.25 + size / 0.12))))
        blue, red = Player("Blue", "calm", 1.5, (-1, -0.3)).move_to([3.6, -1.5, 0]), Player("Red", "calm", 1.5, (-1, 0.3)).move_to([3.6, 1.6, 0])
        with self.say("balance3") as b:
            b.until("draw", 0.1)
            self.play(Create(square), run_time=0.6)
            b.until("bluff", 0.9)
            self.play(FadeIn(x_name), FadeIn(blue), run_time=0.5)
            b.until("call", 0.9)
            self.play(FadeIn(y_name), FadeIn(red), run_time=0.5)
            b.until("pushed", 2.6)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.012), run_time=1.6)

        starts = [(0.5 + r * np.cos(t), 0.5 + r * np.sin(t)) for r, t in ((0.09, 0.4), (0.17, 2.1), (0.17, 5.2), (0.25, 1.0), (0.25, 3.6), (0.33, 2.6), (0.33, 5.9), (0.41, 0.2), (0.41, 3.2), (0.45, 4.4))]
        length = 11.0
        paths = [self.orbit(s, length) for s in starts]
        hues = [GOLD, BLUE, RED, GREEN, PURPLE, GOLD, BLUE, GREEN, RED, PURPLE]
        dots = VGroup(*[Dot(self.at(*p[0]), radius=0.09, color=h) for p, h in zip(paths, hues)])
        tails = VGroup(*[VMobject(stroke_color=h, stroke_width=4, stroke_opacity=0.7) for h in hues])
        clock = {"t": 0.0}

        def flow(mob, dt):
            clock["t"] = min(clock["t"] + dt, length)
            i = int(clock["t"] * 60)
            for d, tail, p in zip(mob[0], mob[1], paths):
                i_ = min(i, len(p) - 1)
                d.move_to(self.at(*p[i_]))
                recent = p[max(0, i_ - 55):i_ + 1:5]
                if len(recent) > 1:
                    tail.set_points_as_corners([self.at(*q) for q in recent])

        swarm = VGroup(dots, tails)
        with self.say("balance4", gap=2.4) as b:
            self.play(FadeIn(dots, scale=0.4), arrows.animate.set_opacity(0.45), run_time=0.6)
            swarm.add_updater(flow)
            self.add(swarm)
        centre = Dot(self.at(self.GAME.balanced_bluff, self.GAME.balanced_call), radius=0.13, color=WHITE).set_z_index(5)
        with self.say("balance5", gap=0.7) as b:
            b.until("middle", 0.3)
            swarm.remove_updater(flow)
            self.sfx("good", 0.8)
            halo = Circle(radius=0.6, color=GOLD, stroke_width=6).move_to(centre)
            self.play(FadeOut(swarm), FadeIn(centre, scale=0.3), Create(halo), run_time=0.7)
            b.until("punish", 0.4)
            self.play(blue.feel("happy", (-1, 0.2)), red.feel("bored", (-1, 0)), run_time=0.5)
            b.until("proved", 1.6)
            year = VGroup(bold("1928", 64, GOLD), words("John von Neumann", 36, CREAM)).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([4.0, 0.1, 0])
            self.play(FadeOut(blue), FadeOut(red), FadeIn(year, shift=UP * 0.15), run_time=0.6)
            b.until("gt", 0.2)
            self.play(FadeIn(italic("game theory", 44, CREAM).next_to(year, DOWN, buff=0.5, aligned_edge=LEFT)), run_time=0.5)
        extras = [m for m in self.mobjects if m not in (square, x_name, y_name, arrows, centre)]
        with self.say("balance6", gap=0.9) as b:
            self.play(*[FadeOut(m) for m in extras], run_time=0.4)
            b.until("point", 0.4)
            person = Dot(self.at(0.5, 0.9), radius=0.16, color=RED).set_z_index(6)
            red = Player("Red", "happy", 1.7, (-1, 0)).move_to([3.4, 1.7, 0])
            self.play(FadeIn(person, scale=0.3), FadeIn(red), run_time=0.5)
            says = lambda t, y: words(t, 38, CREAM).move_to([4.9, y, 0]).align_to([2.6, 0, 0], LEFT)
            b.until("stop", 0.4)
            left = Arrow(self.at(0.5, 0.9), self.at(0.05, 0.9), buff=0.2, color=BLUE, stroke_width=9).set_z_index(5)
            t1 = VGroup(says("calls too much?", 0.35), bold("don't bluff", 40, BLUE).move_to([0, -0.25, 0]).align_to([2.6, 0, 0], LEFT))
            self.play(GrowArrow(left), FadeIn(t1), run_time=0.6)
            b.until("more", 2.0)
            self.play(FadeOut(left), person.animate.move_to(self.at(0.5, 0.1)), red.feel("worried", (-1, 0)), t1.animate.set_opacity(0.35), run_time=0.6)
            right = Arrow(self.at(0.5, 0.1), self.at(0.95, 0.1), buff=0.2, color=BLUE, stroke_width=9).set_z_index(5)
            t2 = VGroup(says("folds too much?", -1.35), bold("bluff more", 40, BLUE).move_to([0, -1.95, 0]).align_to([2.6, 0, 0], LEFT))
            self.play(GrowArrow(right), FadeIn(t2), run_time=0.6)
        self.clear_all()


#: What people usually raise with, and what they usually raise again with.
RAISES = Range.of("AA", "KK", "QQ", "JJ", "TT", "99", "88", "77", "AK", "AQ", "AJ", "ATs", "A9s", "A8s", "A5s", "A4s", "KQ", "KJs", "KTs", "QJs", "QTs", "JTs", "T9s", "98s")
RAISES_AGAIN = Range.of("AA", "KK", "AK")


class Reading(NarratedScene):
    CELL = 0.5

    def construct(self):
        self.chapter()
        self.cloud()
        self.which()

    def cloud(self):
        red = Player("Red", "calm", 2.1, (-1, 0)).move_to([4.6, 0.6, 0])
        backs = card_row("?? ??", 1.5).next_to(red, DOWN, buff=0.35)
        origin = np.array([-2.4, -0.05, 0])
        dots, owners = VGroup(), []
        for hand in all_starting_hands():
            r, c = hand.grid_position
            middle = origin + np.array([(c - 6) * self.CELL, (6 - r) * self.CELL, 0])
            n = len(hand.combos)
            for k in range(n):
                q, w = divmod(k, 4)
                rows = (n + 3) // 4
                across = min(4, n - q * 4)
                spot = middle + np.array([(w - (across - 1) / 2) * 0.11, ((rows - 1) / 2 - q) * 0.13, 0])
                dots.add(Square(0.07, stroke_width=0, fill_opacity=1, fill_color=GOLD if hand.is_pair else CREAM).move_to(spot))
                owners.append(hand)
        assert len(dots) == 1326
        ranks = VGroup(*[words(r.label, 24, DUST).move_to(origin + np.array([(i - 6) * self.CELL, 6.75 * self.CELL, 0])) for i, r in enumerate(RANKS_HIGH_TO_LOW)],
                       *[words(r.label, 24, DUST).move_to(origin + np.array([-6.8 * self.CELL, (6 - i) * self.CELL, 0])) for i, r in enumerate(RANKS_HIGH_TO_LOW)])
        with self.say("read1") as b:
            self.play(FadeIn(red), run_time=0.4)
            self.deal(*backs)
            b.until("could", 1.2)
            mystery = words("?", 110, GOLD).move_to([0, 0.4, 0])
            self.play(FadeIn(mystery, scale=0.7), run_time=0.5)
        with self.say("read2") as b:
            self.play(FadeOut(mystery), FadeIn(ranks), run_time=0.4)
            rng = np.random.default_rng(3)
            order = rng.permutation(len(dots))
            waves = [VGroup(*[dots[i] for i in chunk]) for chunk in np.array_split(order, 24)]
            self.play(LaggedStart(*[FadeIn(w) for w in waves], lag_ratio=0.12), run_time=2.4)
            b.until("pair", 0.2)
            sample = [i for i, h in enumerate(owners) if str(h) == "QJs"][0]
            ring = Circle(radius=0.16, color=BLUE, stroke_width=6).move_to(dots[sample])
            shown = card_row("Qs Js", 1.0).move_to([2.1, 2.3, 0])
            link = Line(ring.get_right(), shown.get_left() + LEFT * 0.08, color=BLUE, stroke_width=4)
            self.play(Create(ring), Create(link), FadeIn(shown, shift=RIGHT * 0.3), run_time=0.6)
            b.until("any", 0.3)
            self.play(FadeOut(ring), FadeOut(link), FadeOut(shown), run_time=0.4)
        split = lambda keep, live: ([i for i in live if owners[i] in keep.weights], [i for i in live if owners[i] not in keep.weights])
        live, gone = split(RAISES, range(len(dots)))
        final, gone2 = split(RAISES_AGAIN, live)
        assert len(final) == RAISES_AGAIN.combo_count() == 28
        with self.say("read3", gap=0.8) as b:
            b.until("raises", 0.1)
            pile = chips(60, "Red", 0.46, 4).move_to([2.15, -1.5, 0])
            self.sfx("chips")
            self.play(FadeIn(pile, target_position=red.get_center()), red.feel("sly", (-1, 0)), run_time=0.5)
            b.until("away", 0.9)
            self.sfx("sweep", 0.7)
            self.play(*[dots[i].animate.set_fill(opacity=0.07) for i in gone], run_time=1.0)
            b.until("again", 0.1)
            more = chips(200, "Red", 0.46, 10).move_to([2.15, -2.75, 0])
            self.sfx("chips", 1.1)
            self.play(FadeIn(more, target_position=red.get_center()), run_time=0.5)
            b.until("left", 1.0)
            self.sfx("sweep", 0.7)
            self.play(*[dots[i].animate.set_fill(opacity=0.07) for i in gone2], *[dots[i].animate.set_fill(GOLD, 1).scale(1.5) for i in final], run_time=1.0)
        self.clear_all(0.5)

    def which(self):
        names = ("As Ah", "Ks Kh", "As Kh")
        xs = (-4.5, 0, 4.5)
        fans = VGroup(*[card_row(n, 1.7, -0.45).move_to([x, 0.6, 0]) for n, x in zip(names, xs)])
        for f in fans:
            f[0].rotate(0.1), f[1].rotate(-0.1)
        with self.say("read4", gap=0.2) as b:
            b.until("options", 0.1)
            for f in fans:
                self.sfx("card", 0.7)
                self.play(FadeIn(f, shift=DOWN * 0.3), run_time=0.45)
                self.hold(0.35)
            b.until("likely", 0.7)
            self.pose("Which is most likely?", at=[0, -2.4, 0], size=44)
        self.think(7.0)

        def web(rank_a: str, rank_b: str, x: float):
            """Every line is one pair of real cards."""
            if rank_a == rank_b:
                pack = [mini_card(c, 0.8) for c in cards(" ".join(rank_a + s for s in "shdc"))]
                for c, (dx, dy) in zip(pack, ((-0.85, 0.85), (0.85, 0.85), (0.85, -0.85), (-0.85, -0.85))):
                    c.move_to([x + dx, -0.3 + dy, 0])
                pairs = [(i, j) for i in range(4) for j in range(i + 1, 4)]
            else:
                pack = [mini_card(c, 0.62) for c in cards(" ".join([rank_a + s for s in "shdc"] + [rank_b + s for s in "shdc"]))]
                for k, c in enumerate(pack):
                    c.move_to([x + (-1.2 if k < 4 else 1.2), 1.0 - (k % 4) * 0.85, 0])
                pairs = [(i, 4 + j) for i in range(4) for j in range(4)]
            edges = VGroup(*[Line(pack[i].get_center(), pack[j].get_center(), color=GOLD, stroke_width=4).set_z_index(-1) for i, j in pairs])
            return VGroup(*pack), edges

        hands = Range.of("AA", "KK", "AK")
        count = lambda name: int(sum(hands.combos_of(h) for h in Range.of(name).weights))
        assert [count(n) for n in ("AA", "KK", "AK")] == [6, 6, 16]
        with self.say("read5", gap=0.8) as b:
            b.until("make", 0.5)
            self.play(*[f.animate.scale(0.62).move_to([x, 2.75, 0]) for f, x in zip(fans, xs)], run_time=0.6)
            totals = []
            for (a, z, x, name), show, tell in zip((("A", "A", xs[0], "AA"), ("K", "K", xs[1], "KK"), ("A", "K", xs[2], "AK")), ("aces", "kings", "king"), ("six", "kings", "sixteen")):
                b.until(show, 0.7 if name != "AK" else 2.4)
                pack, edges = web(a, z, x)
                self.play(LaggedStart(*[FadeIn(c, scale=0.7) for c in pack], lag_ratio=0.08), run_time=0.5)
                for k in range(len(edges)):
                    self.sfx("tick", 0.3, delay=(0.15 if name != "KK" else 0.07) * k)
                self.play(LaggedStart(*[Create(e) for e in edges], lag_ratio=0.5), run_time={"AA": 1.3, "KK": 0.6, "AK": 1.9}[name])
                if name != "KK":
                    b.until(tell, 0.1)
                totals.append(bold(str(count(name)), 64, GOLD).move_to([x, -2.7, 0]))
                self.play(FadeIn(totals[-1], scale=0.7), run_time=0.3)
            b.until("together", 0.6)
            box = RoundedRectangle(width=4.1, height=7.0, corner_radius=0.2, color=BLUE, stroke_width=6).move_to([xs[2], 0.1, 0])
            self.play(Create(box), run_time=0.6)
        self.clear_all(0.5)
        red = Player("Red", "calm", 2.6, (-0.2, 0)).move_to([0, -0.3, 0])
        with self.say("read6", gap=0.9) as b:
            self.play(FadeIn(red), run_time=0.4)
            b.until("face", 0.1)
            for mood in ("sly", "worried", "happy"):
                self.play(red.feel(mood, (0, 0)), run_time=0.22)
            b.until("more", 1.6)
            piles = VGroup(*[chips(a, "Red", 0.55, 6).move_to([3.3 + i * 1.1, -1.0, 0], aligned_edge=DOWN) for i, a in enumerate((15, 45, 90))])
            for p in piles:
                self.sfx("chips", 0.7)
                self.play(FadeIn(p, target_position=red.get_center()), run_time=0.35)
        self.clear_all()
