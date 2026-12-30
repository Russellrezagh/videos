"""The hook, and the philosophy of luck."""
from manim import *

from domain.cards import Suit
from domain.games import BentCoin
from studio.mobjects import *
from studio.scene import NarratedScene
from studio.theme import *

HERO, TURN_BOARD = "6h 5h", "Kh 9h 2c Js"  # the hand the whole video keeps coming back to


class ColdOpen(NarratedScene):
    def construct(self):
        table = HandTable(HERO, TURN_BOARD, pot=100, bet=50)
        table.board.shift(LEFT * 0.68)
        slot = table.empty_slot()

        self.wait(0.4)
        with self.say("open1") as b:
            b.until("pot")
            self.sfx("chips")
            self.play(FadeIn(table.pot[0], shift=DOWN * 0.6), FadeIn(table.pot[1:]), run_time=0.7)
            self.deal(*table.board, run_time=1.2)
            self.play(Create(slot[0]), FadeIn(slot[1]), run_time=0.6)

        hearts = VGroup(*[suit_shape(Suit.HEARTS, 0.42, CARD_RED) for _ in range(4)],
                        suit_shape(Suit.HEARTS, 0.42, CARD_RED).set_fill(opacity=0).set_stroke(MUTED, 2.5))
        hearts.arrange(RIGHT, buff=0.16)
        need = bold("one more heart wins", 28, IVORY).next_to(hearts, DOWN, buff=0.25)
        VGroup(hearts, need).next_to(table.hero, RIGHT, buff=0.7)
        with self.say("open2") as b:
            b.until("hand")
            self.deal(*table.hero, start=DOWN * 6)
            self.play(FadeIn(table.hero_name), run_time=0.3)
            b.until("need", 0.5)
            reds = [table.hero[0], table.hero[1], table.board[0], table.board[1]]
            self.play(*[m.animate(rate_func=there_and_back).shift(UP * 0.18) for m in reds],
                      LaggedStart(*[TransformFromCopy(m[-1], h) for m, h in zip(reds, hearts)], lag_ratio=0.12),
                      FadeIn(hearts[4]), run_time=1.1)
            self.play(FadeIn(need), hearts[4].animate(rate_func=there_and_back).scale(1.35), run_time=0.8)

        ask = self.question("Pay $50?").next_to(table.bet, DOWN, buff=0.55)
        with self.say("open3") as b:
            self.play(FadeIn(table.villain, shift=DOWN * 0.3), FadeIn(table.villain_name), run_time=0.5)
            b.until("bet")
            self.sfx("chips")
            self.play(FadeIn(table.bet, shift=RIGHT * 0.2 + DOWN * 0.8), run_time=0.7)
            b.until("ask")
            self.play(FadeOut(VGroup(hearts, need)), GrowFromCenter(ask), run_time=0.5)
        self.wait(0.5)

        small = table.stake(25, "them", "they bet", table.SIDE)
        ask2 = self.question("Pay $25?").move_to(ask)
        with self.say("open4") as b:
            b.until("same")
            self.play(Indicate(table.hero, 1.06, color=None), Indicate(table.villain, 1.06, color=None), run_time=0.9)
            b.until("small", 0.35)
            self.sfx("chips")
            self.play(FadeOut(table.bet[0][1]) if len(table.bet[0]) > 1 else Wait(0.01),
                      ReplacementTransform(table.bet[0][0], small[0]), ReplacementTransform(table.bet[1], small[1]),
                      FadeTransform(table.bet[2], small[2]), FadeTransform(ask, ask2), run_time=0.7)
        self.wait(0.4)

        left, right = self.verdict("50", "NO", BAD, -3.5), self.verdict("25", "YES", GOOD, 3.5)
        everything = Group(*[m for m in self.mobjects if m is not self.camera.frame])
        with self.say("open5") as b:
            self.play(FadeOut(everything), FadeIn(left[:3]), FadeIn(right[:3]), run_time=0.7)
            b.until("no")
            self.sfx("fold")
            self.play(FadeIn(left[3], scale=1.6), run_time=0.35)
            b.until("yes")
            self.sfx("good")
            self.play(FadeIn(right[3], scale=1.6), run_time=0.35)
            b.until("price", 0.45)
            self.play(*[m.animate.set_opacity(0.18) for v in (left, right) for m in (v[1], v[3])],
                      *[v[2].animate.scale(1.18) for v in (left, right)], run_time=0.7)

        first = serif("Poker is a game about prices", 64)
        first[13:].set_color(IVORY)
        first[-6:].set_color(PRICE)
        second = serif("that happens to be played with cards.", 40, MUTED, weight="NORMAL")
        VGroup(first, second).arrange(DOWN, buff=0.45)
        with self.say("open6", gap=0.6) as b:
            b.until("title", 0.6)
            self.play(FadeOut(VGroup(left, right)), run_time=0.45)
            self.play(FadeIn(first, shift=UP * 0.3), run_time=0.8)
            self.play(FadeIn(second, shift=UP * 0.2), run_time=0.8)

        ring = Circle(radius=1.35, color=LINE, stroke_width=10)
        sweep = Arc(radius=1.35, start_angle=PI / 2, angle=-TAU + 0.001, color=PRICE, stroke_width=12)
        five = serif("5", 110)
        clock = VGroup(ring, sweep, five, words("seconds", 28, MUTED).next_to(ring, DOWN, buff=0.3))
        title = serif("The Price of a Hand", 92)
        sub = words("The math of poker, and how to play it well", 34, MUTED).next_to(title, DOWN, buff=0.45)
        suits = VGroup(*[suit_shape(s, 0.42, IVORY if not s.is_red else CARD_RED)
                         for s in (Suit.SPADES, Suit.HEARTS, Suit.CLUBS, Suit.DIAMONDS)])
        suits.arrange(RIGHT, buff=0.4).next_to(title, UP, buff=0.6)
        with self.say("open7") as b:
            self.play(FadeOut(VGroup(first, second), shift=UP * 0.3), run_time=0.5)
            self.play(FadeIn(VGroup(ring, five, clock[3])), run_time=0.5)
            b.until("five", 0.2)
            self.play(Create(sweep), run_time=max(1.0, b.left - 0.2), rate_func=linear)
        self.play(FadeOut(clock), run_time=0.4)
        self.sfx("whoosh", 0.5)
        self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.3) for s in suits], lag_ratio=0.15),
                  FadeIn(title, scale=0.94), run_time=1.0)
        self.play(FadeIn(sub), run_time=0.5)
        self.wait(1.8)
        self.clear_table(0.6)

    @staticmethod
    def question(text):
        label = serif(text, 40, NIGHT)
        box = RoundedRectangle(width=label.width + 0.6, height=label.height + 0.45, corner_radius=0.2, stroke_width=0,
                               fill_color=PRICE, fill_opacity=1)
        return VGroup(box, label.move_to(box))

    @staticmethod
    def verdict(amount, answer, color, x):
        box = panel(6.0, 5.6)
        hand = card_row(HERO, 1.7).shift(UP * 1.45)
        bet = VGroup(words("the bet", 26, MUTED), bold(f"${amount}", 76, PRICE)).arrange(DOWN, buff=0.16).shift(DOWN * 0.45)
        word = serif(answer, 80, color).shift(DOWN * 2.0)
        return VGroup(box, hand, bet, word).shift(RIGHT * x)


class Luck(NarratedScene):
    def construct(self):
        self.open_chapter("THE PHILOSOPHY", Suit.SPADES)
        self.professionals()
        self.bent_coin()
        self.many_players()
        self.decision_vs_result()

    def professionals(self):
        crowd = VGroup(*[player("", MUTED, 0.95)[0] for _ in range(24)]).arrange_in_grid(3, 8, buff=(0.75, 0.5))
        winners = (3, 12, 21)
        with self.say("luck1") as b:
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.15) for p in crowd], lag_ratio=0.03), run_time=1.6)
            rng = np.random.default_rng(5)
            for _ in range(3):  # three nights of pure luck: different people up each time
                up = rng.permutation(24)
                self.play(*[crowd[i].animate.set_fill(CHANCE if k < 10 else BAD if k < 20 else MUTED)
                            for k, i in enumerate(up)], run_time=0.5)
                self.hold(0.45)
            b.until("q", 0.2)
            stars = VGroup()
            for i in winners:
                arrow = Polygon([-0.16, 0, 0], [0.16, 0, 0], [0, 0.26, 0], stroke_width=0, fill_color=PRICE, fill_opacity=1)
                stars.add(arrow.next_to(crowd[i], UP, buff=0.1))
            self.play(*[p.animate.set_fill(MUTED, 0.3) for i, p in enumerate(crowd) if i not in winners],
                      *[crowd[i].animate.set_fill(PRICE) for i in winners], FadeIn(stars, shift=UP * 0.2), run_time=0.8)
        self.clear_table(0.4)

    def bent_coin(self):
        coin = VGroup(Circle(radius=1.3, stroke_color="#FFE1A0", stroke_width=6, fill_color=PRICE, fill_opacity=1),
                      Circle(radius=1.05, stroke_color="#B7801F", stroke_width=3), serif("H", 110, "#6E4A0B"))
        coin.apply_function(lambda p: p + 0.045 * np.array([0, p[0] ** 2 - 0.6, 0]))  # slightly bent
        coin.shift(UP * 1.3)
        width = 9
        heads = Rectangle(width=width * 0.55, height=0.8, stroke_width=0, fill_color=CHANCE, fill_opacity=1)
        tails = Rectangle(width=width * 0.45, height=0.8, stroke_width=0, fill_color=BAD, fill_opacity=1)
        VGroup(heads, tails).arrange(RIGHT, buff=0.05).shift(DOWN * 1.25)
        labels = VGroup(bold("heads 55%", 30, NIGHT).move_to(heads), bold("tails 45%", 30, NIGHT).move_to(tails))
        plus, minus = bold("+$1", 54, CHANCE).next_to(heads, DOWN, buff=0.35), bold("−$1", 54, BAD).next_to(tails, DOWN, buff=0.35)
        with self.say("luck2") as b:
            b.until("coin", 0.4)
            self.play(FadeIn(coin, shift=DOWN * 0.5), run_time=0.5)
            self.play(coin.animate(rate_func=there_and_back).stretch(0.08, 0), run_time=0.45)
            self.play(coin.animate(rate_func=there_and_back).stretch(0.08, 0), run_time=0.45)
            b.until("p", 0.3)
            self.play(GrowFromEdge(heads, LEFT), GrowFromEdge(tails, RIGHT), FadeIn(labels), run_time=0.8)
            b.until("win")
            self.sfx("chips", 0.6)
            self.play(FadeIn(plus, shift=UP * 0.2), run_time=0.35)
            b.until("lose")
            self.play(FadeIn(minus, shift=DOWN * 0.2), run_time=0.35)
        self.clear_table(0.4)

    def many_players(self):
        """40 people, the same coin, three different amounts of patience."""
        coin = BentCoin(0.55)
        rng = np.random.default_rng(12)
        panels = VGroup(*[self.path_panel(coin, n, span, rng) for n, span in
                          ((10, (-8, 8)), (100, (-22, 40)), (1000, (-60, 190)))])
        panels.arrange(RIGHT, buff=0.35).move_to(UP * 0.1)
        head = words("40 people flip the same coin", 32, MUTED).to_edge(UP, buff=0.45)
        key = VGroup(bold("ahead", 26, CHANCE), bold("behind", 26, BAD)).arrange(RIGHT, buff=0.5).next_to(head, DOWN, buff=0.18)

        def reveal(p, seconds):
            self.play(FadeIn(p.frame_group), run_time=0.4)
            self.play(*[Create(line) for line in p.paths], run_time=seconds, rate_func=linear)
            self.play(FadeIn(p.percent, shift=UP * 0.2), run_time=0.4)

        with self.say("luck3") as b:
            self.play(FadeIn(head), FadeIn(key), run_time=0.4)
            b.until("ten", 0.5)
            reveal(panels[0], 1.3)
            b.until("cant")
            self.play(Indicate(panels[0].percent, 1.2, color=None), run_time=0.8)
        with self.say("luck4") as b:
            reveal(panels[1], 1.6)
            b.until("thousand", 0.5)
            reveal(panels[2], 1.7)
        with self.say("luck5", gap=0.7) as b:
            self.play(self.zoom(panels[2].plot, 6.4, 1.3), run_time=1.3)
            b.until("out")
            self.play(panels[2].paths.animate.set_stroke(width=3.4), run_time=0.5)
        self.play(self.pull_back(0.8))
        self.clear_table(0.4)

    @staticmethod
    def path_panel(coin, flips, span, rng):
        w, h = 4.2, 3.7
        box = panel(w, h)
        lo, hi = span
        steps = rng.random((4000, flips)) < coin.chance
        walks = np.concatenate([np.zeros((4000, 1)), np.where(steps, 1, -1).cumsum(axis=1)], axis=1)
        # draw 40 people whose share of winners matches the exact probability
        exact = coin.chance_ahead_after(flips)
        ahead, behind = walks[walks[:, -1] > 0], walks[walks[:, -1] <= 0]
        k = min(40, round(40 * exact))
        chosen = np.concatenate([behind[:40 - k], ahead[:k]])
        pick = np.unique(np.linspace(0, flips, min(flips, 90) + 1).round().astype(int))
        to_point = lambda i, v: np.array([-w / 2 + 0.25 + (w - 0.5) * i / flips,
                                          -h / 2 + 0.2 + (h - 0.4) * (np.clip(v, lo, hi) - lo) / (hi - lo), 0])
        paths = VGroup()
        for walk in chosen:
            line = VMobject(stroke_width=2, stroke_opacity=0.75, stroke_color=CHANCE if walk[-1] > 0 else BAD)
            line.set_points_as_corners([to_point(i, walk[i]) for i in pick])
            paths.add(line)
        zero = DashedLine(to_point(0, 0), to_point(flips, 0), color=MUTED, stroke_width=2)
        title = bold(f"{flips:,} flips", 32).next_to(box, UP, buff=-0.52).align_to(box, LEFT).shift(RIGHT * 0.25)
        label = "50%" if flips == 10 else "82%" if flips == 100 else "99.9%"
        assert abs(float(label[:-1]) / 100 - exact) < 0.006, (label, exact)
        percent = VGroup(serif(label, 60, CHANCE), words("are ahead", 26, MUTED)).arrange(DOWN, buff=0.12)
        percent.next_to(box, DOWN, buff=0.25)
        out = VGroup(box, zero, title, paths, percent)
        out.frame_group, out.paths, out.percent, out.plot = VGroup(box, zero, title), paths, percent, box
        return out

    def decision_vs_result(self):
        cw, ch = 4.3, 2.2
        cells = VGroup(*[panel(cw, ch) for _ in range(4)]).arrange_in_grid(2, 2, buff=0.22).shift(RIGHT * 1.4 + DOWN * 0.45)
        texts = [("Deserved", "keep going", GOOD), ("Unlucky", "do it again anyway", GOOD),
                 ("Lucky", "don't do it again", BAD), ("Fair", "learn from it", BAD)]
        inside = VGroup(*[VGroup(serif(a, 44, c), words(t, 26, MUTED)).arrange(DOWN, buff=0.18).move_to(cell)
                          for (a, t, c), cell in zip(texts, cells)])
        cols = VGroup(*[bold(t, 32).next_to(cells[i], UP, buff=0.25) for i, t in enumerate(("you won", "you lost"))])
        rows = VGroup(*[bold(t, 32).next_to(cells[2 * i], LEFT, buff=0.4) for i, t in enumerate(("good decision", "bad decision"))])
        with self.say("luck6") as b:
            self.play(FadeIn(cells), FadeIn(cols), FadeIn(rows), run_time=0.8)
            b.until("gl")
            self.play(cells[1].animate.set_stroke(GOOD, 5), FadeIn(inside[1], scale=1.1), run_time=0.5)
            b.until("bw")
            self.play(cells[2].animate.set_stroke(BAD, 5), FadeIn(inside[2], scale=1.1), run_time=0.5)
            b.until("result", 0.8)
            self.play(FadeIn(inside[0]), FadeIn(inside[3]), cols.animate.set_color(PRICE), rows.animate.set_opacity(0.35), run_time=0.6)
            b.until("decision", 0.5)
            self.play(cols.animate.set_color(IVORY).set_opacity(0.35), rows.animate.set_color(PRICE).set_opacity(1), run_time=0.6)
        self.clear_table(0.4)
        wrong = serif("Did I win?", 64, MUTED).shift(UP * 1.5)
        strike = Line(wrong.get_left() + LEFT * 0.2, wrong.get_right() + RIGHT * 0.2, color=BAD, stroke_width=8)
        right = lines("Would I make this same bet", "ten thousand times?", size=66, make=serif, buff=0.3).shift(DOWN * 0.8)
        right[1].set_color(PRICE)
        with self.say("luck7", gap=0.8) as b:
            self.hold(0.8)
            self.play(FadeIn(wrong), run_time=0.5)
            self.play(Create(strike), run_time=0.4)
            b.until("ask")
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in right], lag_ratio=0.6), run_time=1.6)
        self.clear_table(0.5)
