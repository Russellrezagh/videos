"""What could they have? Beliefs, evidence, and counting combinations."""
from manim import *

from domain.cards import Suit, cards
from domain.pricing import Bet
from domain.ranges import RANKS_HIGH_TO_LOW, Range, StartingHand, all_starting_hands, equity_vs_range
from studio.mobjects import *
from studio.scene import NarratedScene
from studio.theme import *

from scenes.outs import percent

# A typical raising range, about one hand in six. Real players vary.
OPENS = Range.of(*"AA KK QQ JJ TT 99 88 77 66 55 AK AQ AJ ATs A9s A8s A7s A5s KQ KJs KTs QJs QTs JTs T9s 98s".split())
RERAISES = Range.of("AA", "KK", "AK")
QUEENS = cards("Qh Qs")


class HandGrid(VGroup):
    """The 13x13 chart. Brightness is belief."""

    def __init__(self, cell: float = 0.5):
        super().__init__()
        self.cells: dict[StartingHand, VGroup] = {}
        for hand in all_starting_hands():
            row, col = hand.grid_position
            box = Rectangle(width=cell * 0.93, height=cell * 0.93, stroke_width=0, fill_color=PANEL, fill_opacity=1)
            name = bold(str(hand), 18, IVORY)
            name.scale(min(1, cell * 0.72 / name.width))
            tile = VGroup(box, name).move_to([(col - 6) * cell, (6 - row) * cell, 0])
            self.cells[hand] = tile
            self.add(tile)

    def paint(self, belief: Range, color=CHANCE):
        """Animations that recolour the grid to show a range."""
        moves = []
        for hand, tile in self.cells.items():
            w = belief.weights.get(hand, 0.0)
            moves.append(tile[0].animate.set_fill(color if w else PANEL, 0.25 + 0.7 * w if w else 0.75))
            moves.append(tile[1].animate.set_fill(NIGHT if w > 0.5 else MUTED, 1 if w else 0.35))
        return moves

    def paint_groups(self, groups: dict[str, list[StartingHand]]):
        moves = []
        for color, hands in groups.items():
            for h in hands:
                moves += [self.cells[h][0].animate.set_fill(color, 0.95), self.cells[h][1].animate.set_fill(NIGHT, 1)]
        return moves


class Ranges(NarratedScene):
    def construct(self):
        self.open_chapter("READING PEOPLE", Suit.HEARTS)
        self.one_or_many()
        self.the_grid()
        self.counting()
        self.queens()

    def one_or_many(self):
        single = VGroup(CardMob(None, 2.2), CardMob(None, 2.2)).arrange(RIGHT, buff=0.15).move_to(LEFT * 3.7 + UP * 0.3)
        q = serif("What do they have?", 38, MUTED).next_to(single, DOWN, buff=0.6)
        fan = VGroup(*[card_row(t, 1.25, 0.05) for t in ("As Ah", "Kd Kc", "Ac Kh", "Qs Qd", "Jh Ts", "9c 8c")])
        fan.arrange_in_grid(3, 2, buff=(0.6, 0.22)).move_to(RIGHT * 3.5 + UP * 0.45)
        q2 = serif("What could they have?", 38, PRICE).next_to(fan, DOWN, buff=0.45)
        q.set_y(q2.get_y())
        with self.say("range1") as b:
            self.play(FadeIn(single, shift=DOWN * 0.2), run_time=0.6)
            b.until("what")
            self.play(FadeIn(q, shift=UP * 0.15), run_time=0.5)
            b.until("could", 0.5)
            self.deal(*fan, start=RIGHT * 9, lag=0.1)
            self.play(FadeIn(q2, shift=UP * 0.15), VGroup(single, q).animate.set_opacity(0.3), run_time=0.5)
        self.clear_table(0.4)

    def the_grid(self):
        grid = HandGrid(0.545).move_to(LEFT * 3.0)
        hands = all_starting_hands()
        side = RIGHT * 4.1
        labels = [bold("pairs", 40, PRICE), bold("same suit", 40, CHANCE), bold("mixed suits", 40, "#B9A6F7")]
        VGroup(*labels).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(side + UP * 0.6)
        name = serif("a range", 64, IVORY).move_to(side + DOWN * 1.9)
        with self.say("range2") as b:
            b.until("grid", 0.4)
            self.play(LaggedStart(*[FadeIn(t) for t in grid], lag_ratio=0.004), run_time=1.0)
            b.until("pairs")
            self.play(*grid.paint_groups({PRICE: [h for h in hands if h.is_pair]}), FadeIn(labels[0]), run_time=0.6)
            b.until("suited")
            self.play(*grid.paint_groups({CHANCE: [h for h in hands if h.suited]}), FadeIn(labels[1]), run_time=0.6)
            b.until("off")
            self.play(*grid.paint_groups({"#B9A6F7": [h for h in hands if not h.suited and not h.is_pair]}), FadeIn(labels[2]), run_time=0.6)
            b.until("set", 0.2)
            self.play(FadeIn(name, shift=UP * 0.2), run_time=0.5)

        anything = Range.anything()
        opened = anything.updated({h: 1.0 for h in OPENS.weights})
        reraised = opened.updated({h: 1.0 for h in RERAISES.weights})

        def tally(action, belief):
            g = VGroup(words(action, 32, MUTED), serif(f"{belief.combo_count():,.0f}", 96, CHANCE),
                       words("possible hands", 30, MUTED)).arrange(DOWN, buff=0.22)
            return g.move_to(side)
        t0, t1, t2 = tally("before any bets", anything), tally("they raise", opened), tally("they raise again", reraised)
        with self.say("range3") as b:
            self.play(FadeOut(VGroup(*labels, name)), run_time=0.3)
            b.until("any", 0.5)
            self.play(*grid.paint(anything), FadeIn(t0), run_time=0.7)
            b.until("raise")
            self.sfx("chips")
            self.play(*grid.paint(opened), FadeOut(t0, shift=UP * 0.2), FadeIn(t1, shift=UP * 0.2), run_time=1.0)
            b.until("reraise")
            self.sfx("chips")
            self.play(*grid.paint(reraised), FadeOut(t1, shift=UP * 0.2), FadeIn(t2, shift=UP * 0.2), run_time=1.0)
            b.until("little", 0.2)
            self.play(*[grid.cells[h].animate(rate_func=there_and_back).scale(1.35) for h in RERAISES.weights], run_time=0.8)

        steps = VGroup(bold("what was possible", 34), serif("×", 44, MUTED), bold("what they just did", 34, PRICE),
                       serif("=", 44, MUTED), bold("what's left", 34, CHANCE)).arrange(DOWN, buff=0.22).move_to(side + UP * 0.9)
        bayes = serif("Bayesian reasoning", 40, PRICE).move_to(side + DOWN * 2.2)
        reading = serif("“reading hands”", 40, IVORY).move_to(side + DOWN * 2.9)
        with self.say("range4") as b:
            b.until("evidence", 0.3)
            self.play(FadeOut(t2), run_time=0.3)
            self.play(FadeIn(steps[0]), *grid.paint(anything), run_time=0.8)
            b.until("rule", 1.0)
            self.play(FadeIn(steps[1:3]), *grid.paint(opened), run_time=0.8)
            self.play(FadeIn(steps[3:]), *grid.paint(reraised), run_time=0.8)
            b.until("bayes")
            self.play(FadeIn(bayes), run_time=0.4)
            b.until("read")
            self.play(FadeIn(reading), run_time=0.4)
        self.clear_table(0.4)

    def counting(self):
        def combos(name, cols, height=0.62):
            hand_list = [c for h in Range.of(name).weights for c in h.combos]
            pairs = VGroup(*[VGroup(mini_card(a, height), mini_card(z, height)).arrange(RIGHT, buff=0.03) for a, z in hand_list])
            return pairs.arrange_in_grid(cols=cols, buff=(0.2, 0.14))
        groups = VGroup(combos("AA", 2), combos("KK", 2), combos("AK", 4))
        groups.arrange(RIGHT, buff=0.95, aligned_edge=UP).move_to(UP * 0.3)
        counts = [len(g) for g in groups]
        assert counts == [6, 6, 16]
        names = VGroup(*[bold(t, 32).next_to(g, UP, buff=0.3) for t, g in zip(("aces", "kings", "ace-king"), groups)])
        totals = VGroup(*[serif(str(n), 72, c) for n, c in zip(counts, (IVORY, IVORY, CHANCE))])
        for t, g in zip(totals, groups):
            t.move_to([g.get_x(), groups.get_bottom()[1] - 0.65, 0])
        share = counts[2] / sum(counts)
        verdict = serif(f"ace-king: {percent(share)} of the time", 48, CHANCE).to_edge(DOWN, buff=0.35)
        title = serif("Count the ways", 48, MUTED).to_edge(UP, buff=0.3)
        with self.say("range5") as b:
            self.play(FadeIn(title), run_time=0.5)
            b.until("list", 0.2)
            self.play(LaggedStart(*[FadeIn(n, shift=DOWN * 0.15) for n in names], lag_ratio=0.5), run_time=1.6)
            b.until("six", 0.2)
            self.sfx("card", 0.7)
            self.play(LaggedStart(*[FadeIn(c, scale=0.8) for c in groups[0]], lag_ratio=0.12), FadeIn(totals[0]), run_time=1.0)
            self.hold(0.6)
            self.sfx("card", 0.7)
            self.play(LaggedStart(*[FadeIn(c, scale=0.8) for c in groups[1]], lag_ratio=0.12), FadeIn(totals[1]), run_time=1.0)
            b.until("sixteen", 0.2)
            self.sfx("card", 0.7)
            self.play(LaggedStart(*[FadeIn(c, scale=0.8) for c in groups[2]], lag_ratio=0.07), FadeIn(totals[2]), run_time=1.3)
            b.until("most", 0.4)
            self.play(VGroup(groups[:2], names[:2], totals[:2]).animate.set_opacity(0.3), FadeIn(verdict, shift=UP * 0.2), run_time=0.6)
        self.clear_table(0.4)

    def queens(self):
        hero = card_row("Qh Qs", 1.9).move_to(UP * 2.6)
        name = words("your queens against…", 30, MUTED).next_to(hero, LEFT, buff=0.6)
        top, width = 0.65, 7.2
        facts = [("aces or kings", Range.of("AA", "KK"), BAD), ("ace-king", Range.of("AK"), GOOD), ("all of them", RERAISES, CHANCE)]
        rows = VGroup()
        for i, (label, belief, color) in enumerate(facts):
            p = equity_vs_range(QUEENS, belief)
            y = 0.75 - i * 1.15
            track = RoundedRectangle(width=width, height=0.66, corner_radius=0.1, stroke_color=LINE, stroke_width=1.5,
                                     fill_color=NIGHT, fill_opacity=0.7).move_to([0.6, y, 0])
            bar = Rectangle(width=width * p / top, height=0.54, stroke_width=0, fill_color=color, fill_opacity=0.95)
            bar.align_to(track, LEFT).shift(RIGHT * 0.05).set_y(y)
            text = bold(label, 30).next_to(track, LEFT, buff=0.35)
            rows.add(VGroup(track, bar, text, serif(percent(p), 54, color).next_to(track, RIGHT, buff=0.35)))
        assert [r[3].text for r in rows] == ["18%", "56%", "40%"]
        price = Bet(1, 1).price
        x = rows[2][0].get_left()[0] + width * price / top
        line = Line([x, rows[2].get_y() - 0.5, 0], [x, rows[2].get_y() + 0.5, 0], color=PRICE, stroke_width=7)
        note = bold(f"price of a full-pot bet: {percent(price)}  →  call", 32, PRICE).next_to(line, DOWN, buff=0.25)
        with self.say("range6", gap=0.8) as b:
            b.until("queens", 0.3)
            self.deal(*hero)
            self.play(FadeIn(name), run_time=0.3)
            for mark, row in zip(("aa", "ak", "avg"), rows):
                b.until(mark, 0.3 if mark != "avg" else 1.2)
                self.play(FadeIn(row[0]), FadeIn(row[2]), run_time=0.3)
                self.play(GrowFromEdge(row[1], LEFT), FadeIn(row[3]), run_time=0.7)
            b.until("compare", 0.4)
            self.play(FadeIn(line, shift=DOWN * 0.2), FadeIn(note), run_time=0.6)
        self.clear_table(0.5)
