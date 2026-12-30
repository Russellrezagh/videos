"""The second way to win, and the balance that stops it being free."""
from manim import *

from domain.cards import Suit
from domain.games import RiverGame
from domain.pricing import Bet
from studio.mobjects import *
from studio.scene import NarratedScene, NarratedScene3D
from studio.theme import *

from scenes.opening import HERO, TURN_BOARD
from scenes.outs import percent
from scenes.price import BIG, CHANCE_NOW, ledger


class Bluffing(NarratedScene):
    def construct(self):
        self.open_chapter("BLUFFING", Suit.SPADES)
        self.two_doors()
        self.most_hands_miss()
        self.pure_bluff()
        self.semi_bluff()

    def two_doors(self):
        boxes = VGroup(panel(5.9, 5.4), panel(5.9, 5.4)).arrange(RIGHT, buff=0.6)
        heads = VGroup(*[serif(t, 56, c).move_to(box).shift(UP * 2.0) for t, c, box in
                         (("Call", MUTED, boxes[0]), ("Bet", PRICE, boxes[1]))])

        def way(text, box, y):
            t = VGroup(check(0.42), bold(text, 32)).arrange(RIGHT, buff=0.35)
            return t.move_to(box).shift(DOWN * y).align_to(box, LEFT).shift(RIGHT * 0.85)
        call1, bet1, bet2 = way("best hand", boxes[0], 0.0), way("best hand", boxes[1], 0.0), way("they fold", boxes[1], 1.2)
        counts = VGroup(*[words(t, 28, MUTED).move_to(box).shift(DOWN * 2.2) for t, box in
                          (("1 way to win", boxes[0]), ("2 ways to win", boxes[1]))])
        with self.say("bluff1") as b:
            self.play(FadeIn(boxes[0]), FadeIn(heads[0]), run_time=0.5)
            b.until("call", -1.0)
            self.play(FadeIn(call1, shift=RIGHT * 0.2), FadeIn(counts[0]), run_time=0.5)
            b.until("bet", 0.3)
            self.play(FadeIn(boxes[1]), FadeIn(heads[1]), run_time=0.4)
            self.hold(0.7)
            self.play(FadeIn(bet1, shift=RIGHT * 0.2), run_time=0.4)
            b.until("they")
            self.sfx("good", 0.7)
            self.play(FadeIn(bet2, shift=RIGHT * 0.2), FadeIn(counts[1]), boxes[1].animate.set_stroke(PRICE, 5), run_time=0.5)
        self.clear_table(0.4)

    def most_hands_miss(self):
        hole = card_row("Ad Qc", 2.0).move_to(LEFT * 4.6)
        flops = VGroup(card_row("Ts 7h 3d", 1.55), card_row("8c 5s 2h", 1.55), card_row("Qh 9d 4c", 1.55))
        flops.arrange(DOWN, buff=0.4).move_to(RIGHT * 1.6)
        verdicts = VGroup(*[(cross(0.5) if i < 2 else check(0.55)).next_to(f, RIGHT, buff=0.6) for i, f in enumerate(flops)])
        note = lines("2 flops in 3", "miss you", size=40, make=serif).next_to(hole, DOWN, buff=0.6)
        with self.say("bluff2") as b:
            self.deal(*hole, start=LEFT * 9)
            b.until("miss", 1.2)
            for f, v in zip(flops, verdicts):
                self.deal(*f, run_time=0.65, lag=0.08)
                self.play(FadeIn(v, scale=1.4), run_time=0.25)
            self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        self.clear_table(0.4)

    def pure_bluff(self):
        hand = card_row("7s 2d", 1.8).shift(UP * 2.5 + LEFT * 3.6)
        head = VGroup(serif("bet $50 into $100", 46), words("with nothing at all", 30, MUTED)).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        head.next_to(hand, RIGHT, buff=0.7)
        results = ledger([100, -50, -50]).shift(DOWN * 0.15)
        tags = VGroup(*[words(t, 26, MUTED).next_to(c, UP, buff=0.18) for t, c in zip(("they fold", "they call", "they call"), results)])
        zero = VGroup(words("break even at", 32, MUTED), serif("1 fold in 3", 60, PRICE)).arrange(RIGHT, buff=0.35).shift(DOWN * 2.2)
        assert abs(BIG.bluff_break_even - 1 / 3) < 1e-9
        with self.say("bluff3") as b:
            self.play(FadeIn(head[0]), run_time=0.5)
            b.until("nothing", 0.3)
            self.deal(*hand)
            self.play(FadeIn(head[1]), run_time=0.3)
            b.until("risk", 0.2)
            for cell, t in zip(results, tags):
                self.play(FadeIn(cell, shift=UP * 0.2), FadeIn(t), run_time=0.4)
            b.until("third", 0.3)
            self.play(FadeIn(zero, shift=UP * 0.2), run_time=0.5)
            b.until("dont")
            self.play(hand.animate.set_opacity(0.15), run_time=0.6)
        self.clear_table(0.4)

    def semi_bluff(self):
        need_air, need_draw = BIG.bluff_break_even, BIG.semi_bluff_break_even(CHANCE_NOW)
        assert 0.09 < need_draw < 0.105
        top = 0.4
        title = words("how often they must fold for a $50 bet to break even", 30, MUTED).to_edge(UP, buff=0.7)

        def row(hand, need, y, color):
            c = card_row(hand, 1.6).move_to([-5.0, y, 0])
            track = RoundedRectangle(width=7.0, height=0.7, corner_radius=0.1, stroke_color=LINE, stroke_width=1.5,
                                     fill_color=NIGHT, fill_opacity=0.7).move_to([0.1, y, 0])
            bar = Rectangle(width=7.0 * need / top, height=0.56, stroke_width=0, fill_color=color, fill_opacity=0.95)
            bar.align_to(track, LEFT).set_y(y).shift(RIGHT * 0.05)
            value = serif(percent(need), 64, color).next_to(track, RIGHT, buff=0.45)
            return VGroup(c, track, bar, value)
        air, draw = row("7s 2d", need_air, 1.3, MUTED), row(HERO, need_draw, -1.0, PRICE)
        lucky = bold("when they call, you still win 1 time in 5", 30, CHANCE).next_to(draw[1], DOWN, buff=0.4)
        with self.say("bluff4") as b:
            self.play(FadeIn(title), FadeIn(air), run_time=0.6)
            b.until("draw", 0.3)
            self.deal(*draw[0], start=LEFT * 9)
            self.play(FadeIn(draw[1]), run_time=0.3)
            b.until("get", 0.2)
            self.play(FadeIn(lucky, shift=UP * 0.15), run_time=0.5)
            b.until("ten", 0.5)
            self.play(GrowFromEdge(draw[2], LEFT), run_time=0.5)
            self.sfx("good", 0.7)
            self.play(FadeIn(draw[3], scale=1.3), run_time=0.4)
        name = serif("semi-bluff", 88, PRICE).shift(UP * 0.4)
        rule = words("bluff with hands that can still improve", 36, IVORY).next_to(name, DOWN, buff=0.5)
        fine = words("(assuming they don't raise you)", 24, MUTED).to_edge(DOWN, buff=0.6)
        with self.say("bluff5", gap=0.7) as b:
            self.play(FadeOut(VGroup(title, air, lucky, draw[1:])), run_time=0.4)
            self.play(draw[0].animate.scale(1.35).move_to(UP * 2.4), FadeIn(name, scale=1.1), run_time=0.7)
            b.until("improve", 1.6)
            self.play(FadeIn(rule, shift=UP * 0.2), FadeIn(fine), run_time=0.6)
        self.clear_table(0.5)


class GameTheory(NarratedScene3D):
    """The saddle: your profit over how often you bluff and how often they call."""

    SIDE, LIFT = 5.6, 3.4

    def construct(self):
        self.game = RiverGame(Bet(pot=100, amount=100))
        self.open_chapter("GAME THEORY", Suit.CLUBS)
        self.adjusting()
        self.saddle()
        self.matching_numbers()
        self.practical()

    # ------------------------------------------------------------------ #
    def adjusting(self):
        g = self.game
        quote = serif("People adjust.", 80)
        with self.say("game1", gap=0.3) as b:
            b.until("learn")
            self.play(FadeIn(quote, scale=0.95), run_time=0.5)
        self.play(FadeOut(quote), run_time=0.35)

        # profit when they always give the best reply to your bluffing frequency
        best_reply = lambda x: min(g.profit(x, 0.0), g.profit(x, 1.0))
        width, y = 9.6, 0.4
        rail = Line([-width / 2, y, 0], [width / 2, y, 0], color=LINE, stroke_width=10)
        ends = VGroup(bold("never bluff", 28, MUTED).next_to(rail.get_left(), DOWN, buff=0.35),
                      bold("always bluff", 28, MUTED).next_to(rail.get_right(), DOWN, buff=0.35))
        knob_at = lambda x: np.array([-width / 2 + width * x, y, 0])
        x = ValueTracker(0.0)
        knob = always_redraw(lambda: Dot(knob_at(x.get_value()), radius=0.2, color=PRICE))
        value = always_redraw(lambda: serif(f"${best_reply(x.get_value()):.0f}", 84, PRICE).move_to(
            knob_at(x.get_value()) + UP * 1.15))
        what = words("your average profit, once they've adjusted", 28, MUTED).to_edge(UP, buff=0.9)
        folds = VGroup(bold("they always fold", 34, BAD)).move_to([-3.6, -1.9, 0])
        calls = VGroup(bold("they always call", 34, BAD)).move_to([3.6, -1.9, 0])
        balance = serif("the balance", 48, GOOD).move_to([0, -1.9, 0])
        with self.say("game2", gap=0.6) as b:
            self.play(FadeIn(rail), FadeIn(ends), FadeIn(what), FadeIn(knob), FadeIn(value), run_time=0.6)
            b.until("never", -0.7)
            self.play(FadeIn(folds, shift=UP * 0.2), run_time=0.4)
            b.until("always", 0.5)
            self.play(x.animate.set_value(1.0), FadeOut(folds), run_time=0.9)
            self.play(FadeIn(calls, shift=UP * 0.2), run_time=0.4)
            b.until("balance", 0.9)
            self.play(x.animate.set_value(g.balanced_bluff), FadeOut(calls), run_time=0.9)
            self.sfx("good", 0.7)
            self.play(FadeIn(balance, shift=UP * 0.2), run_time=0.4)
        knob.clear_updaters(), value.clear_updaters()
        self.clear_table(0.4)

    # ------------------------------------------------------------------ #
    def point(self, bluff, call, lift=0.0):
        s, z = self.SIDE, self.game.profit(bluff, call)
        return np.array([(bluff - 0.5) * s, (call - 0.5) * s, (z - 75) / 50 * self.LIFT + lift])

    def saddle(self):
        surface = Surface(lambda u, v: self.point(u, v), u_range=[0, 1], v_range=[0, 1], resolution=(16, 16),
                          fill_opacity=0.92, stroke_width=0.6, stroke_color=NIGHT, checkerboard_colors=False)
        low, mid, high = ManimColor("#B5473A"), ManimColor("#E9D9A6"), ManimColor("#3E9C6A")
        for face in surface:
            t = np.clip((face.get_center()[2] / self.LIFT + 0.5), 0, 1)
            color = interpolate_color(low, mid, t * 2) if t < 0.5 else interpolate_color(mid, high, t * 2 - 1)
            face.set_fill(color, 0.92)
        s, floor = self.SIDE / 2, -self.LIFT / 2 - 0.15
        base = Square(self.SIDE, color=LINE, stroke_width=2, fill_opacity=0).shift(OUT * floor)
        base.set_shade_in_3d(True)
        bluff_axis = Arrow3D([-s, -s - 0.5, floor], [s, -s - 0.5, floor], color=PRICE, thickness=0.035)
        call_axis = Arrow3D([-s - 0.5, -s, floor], [-s - 0.5, s, floor], color=CHANCE, thickness=0.035)
        up_axis = Arrow3D([-s - 0.5, s + 0.5, floor], [-s - 0.5, s + 0.5, floor + self.LIFT + 0.5], color=GOOD, thickness=0.035)
        self.camera.light_source.move_to([-20, -12, 7])  # low and far: keeps the colours true

        key = VGroup(*[VGroup(Dot(radius=0.11, color=c), bold(t, 28, c)).arrange(RIGHT, buff=0.2)
                       for c, t in ((PRICE, "how often you bluff"), (CHANCE, "how often they call"), (GOOD, "your profit"))])
        key.arrange(DOWN, buff=0.2, aligned_edge=LEFT).to_corner(UL, buff=0.5)
        self.add_fixed_in_frame_mobjects(key)
        self.remove(key)

        def show(m):
            self.add_fixed_in_frame_mobjects(m)
            return FadeIn(m)

        with self.say("game3") as b:
            self.move_camera(phi=66 * DEGREES, theta=-128 * DEGREES, zoom=0.82, run_time=0.8,
                             added_anims=[FadeIn(base)], frame_center=[0, 0, -0.25])
            b.until("xaxis", 0.2)
            self.play(Create(bluff_axis), show(key[0]), run_time=0.7)
            b.until("yaxis", 0.2)
            self.play(Create(call_axis), show(key[1]), run_time=0.7)
            b.until("height", 0.2)
            self.play(Create(up_axis), show(key[2]), run_time=0.6)
            self.play(FadeIn(surface, shift=OUT * 0.6), run_time=0.9)

        ball = Dot3D(self.point(0.5, 0.5, 0.12), radius=0.16, color=IVORY)

        def roll(start, end, seconds):
            (b0, c0), (b1, c1) = start, end
            self.play(UpdateFromAlphaFunc(ball, lambda m, a: m.move_to(self.point(b0 + (b1 - b0) * a, c0 + (c1 - c0) * a, 0.12))),
                      run_time=seconds)

        note = lambda text, color: bold(text, 32, color).to_corner(UR, buff=0.6)
        n1, n2, n3 = note("they call too much: bluff less", GOOD), note("they fold too much: bluff more", GOOD), note("they adjust, and you slide back down", BAD)
        with self.say("game4") as b:
            self.move_camera(theta=-116 * DEGREES, run_time=1.6, added_anims=[FadeIn(ball)])
            b.until("callmuch", 0.6)
            roll((0.5, 0.5), (0.7, 1.0), 0.5)
            self.play(show(n1), run_time=0.25)
            roll((0.7, 1.0), (0.0, 1.0), 1.0)
            b.until("foldmuch", 0.7)
            self.play(FadeOut(n1), run_time=0.2)
            roll((0.0, 1.0), (0.3, 0.0), 0.6)
            self.play(show(n2), run_time=0.25)
            roll((0.3, 0.0), (1.0, 0.0), 1.0)
            b.until("push", 0.4)
            self.play(FadeOut(n2), show(n3), run_time=0.3)
            roll((1.0, 0.0), (1.0, 1.0), 1.2)

        centre = self.point(0.5, 0.5, 0.03)
        level = VGroup(Line(self.point(0, 0.5, 0.04), self.point(1, 0.5, 0.04), color=IVORY, stroke_width=5),
                       Line(self.point(0.5, 0, 0.04), self.point(0.5, 1, 0.04), color=IVORY, stroke_width=5))
        who = VGroup(serif("John von Neumann", 44), words("Theory of parlor games, 1928", 26, MUTED)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        who.to_corner(UR, buff=0.55)
        field = serif("game theory", 44, PRICE).next_to(who, DOWN, buff=0.45).align_to(who, RIGHT)
        with self.say("game5", gap=0.5) as b:
            self.play(FadeOut(n3), run_time=0.2)
            roll((1.0, 1.0), (0.5, 0.5), 0.9)
            self.sfx("good", 0.7)
            self.play(Create(level), ball.animate.scale(1.7).set_color(PRICE), run_time=0.7)
            self.move_camera(theta=-134 * DEGREES, phi=60 * DEGREES, run_time=max(1.0, b.left_until("jvn", 1.0, 3.5) - 0.2))
            b.until("jvn")
            self.play(show(who), run_time=0.5)
            self.move_camera(theta=-150 * DEGREES, run_time=max(1.0, b.left_until("gt") - 0.3))
            self.play(show(field), run_time=0.5)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES, zoom=1, frame_center=ORIGIN)

    # ------------------------------------------------------------------ #
    def matching_numbers(self):
        g = self.game
        assert abs(g.bluffs_among_bets - 1 / 3) < 1e-9 and abs(g.bet.price - 1 / 3) < 1e-9
        bets = VGroup(*[chips(100, "you", 0.85) for _ in range(3)]).arrange(RIGHT, buff=1.9).shift(UP * 1.6)
        tags = VGroup(*[bold(t, 34, c).next_to(s, DOWN, buff=0.35) for s, t, c in
                        zip(bets, ("real", "real", "bluff"), (IVORY, IVORY, BAD))])
        left = VGroup(words("bluffs in your bets", 30, MUTED), serif("33%", 96, BAD)).arrange(DOWN, buff=0.25).move_to([-3.3, -2.0, 0])
        same = serif("=", 96, MUTED).move_to([0, -2.2, 0])
        right = VGroup(words("price they pay to call", 30, MUTED), serif("33%", 96, PRICE)).arrange(DOWN, buff=0.25).move_to([3.3, -2.0, 0])
        with self.say("game6", gap=0.7) as b:
            for s in bets:
                self.sfx("chips", 0.5)
                self.play(FadeIn(s, shift=DOWN * 0.3), run_time=0.35)
            b.until("third")
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in tags], lag_ratio=0.3),
                      bets[2].animate.set_opacity(0.45), run_time=1.0)
            b.until("same", 0.3)
            self.play(FadeIn(left, shift=UP * 0.2), run_time=0.5)
            b.until("price", 0.5)
            self.sfx("good", 0.7)
            self.play(FadeIn(same), FadeIn(right, shift=UP * 0.2), run_time=0.5)
        self.clear_table(0.4)

    def practical(self):
        rows = VGroup()
        for size, name in ((0.5, "½ pot"), (1.0, "full pot"), (2.0, "2× pot")):
            share = Bet(1, size).balanced_bluff_share
            label = words(name, 34)
            back = Rectangle(width=6.4, height=0.62, stroke_width=0, fill_color=CHIP_COLORS["you"], fill_opacity=0.9)
            front = Rectangle(width=6.4 * share, height=0.62, stroke_width=0, fill_color=BAD, fill_opacity=1).align_to(back, RIGHT)
            value = bold(percent(share), 36, BAD)
            label.move_to([-4.9, 0, 0])
            value.next_to(back, RIGHT, buff=0.35)
            rows.add(VGroup(label, back, front, value))
        for i, r in enumerate(rows):
            r.shift(DOWN * i * 0.95)
        rows.move_to(UP * 0.2).shift(LEFT * 0.2)
        head = VGroup(bold("your bets:", 32, MUTED), bold("real hands", 32, "#7FB2E5"), bold("bluffs", 32, BAD)).arrange(RIGHT, buff=0.4)
        head.next_to(rows, UP, buff=0.55)
        never = self.opponent("Never folds", "never bluff them", BAD, -3.5)
        always = self.opponent("Always folds", "bluff them all day", GOOD, 3.5)
        with self.say("game7", gap=0.8) as b:
            b.until("bigger", 0.5)
            self.play(FadeIn(head), run_time=0.4)
            for r in rows:
                self.play(FadeIn(r[:2]), GrowFromEdge(r[2], RIGHT), FadeIn(r[3]), run_time=0.5)
            b.until("nf", 1.3)
            self.play(FadeOut(VGroup(head, rows)), run_time=0.35)
            b.until("nf", 0.3)
            self.play(FadeIn(never[:3]), run_time=0.4)
            self.hold(0.6)
            self.play(FadeIn(never[3], shift=UP * 0.2), run_time=0.35)
            b.until("af", 0.3)
            self.play(FadeIn(always[:3]), run_time=0.4)
            self.hold(0.6)
            self.play(FadeIn(always[3], shift=UP * 0.2), run_time=0.35)
        self.clear_table(0.5)

    @staticmethod
    def opponent(name, advice, color, x):
        box = panel(6.0, 5.2)
        who = player("", MUTED, 1.7)[0].shift(UP * 1.2)
        title = serif(name, 48).shift(DOWN * 0.5)
        tip = bold(advice, 36, color).shift(DOWN * 1.7)
        return VGroup(box, who, title, tip).shift(RIGHT * x)
