"""Question one: how often will I win?"""
from manim import *

from domain.cards import FULL_DECK, Rank, Suit, cards
from domain.chances import FLUSH_DRAW, GUTSHOT, OPEN_ENDED, TWO_OVERCARDS, Draw
from studio.mobjects import *
from studio.scene import NarratedScene
from studio.theme import *

from scenes.opening import HERO, TURN_BOARD

TWO_CARDS = "#B9A6F7"  # chart colour for "two cards to come"


def percent(p: float, digits: int = 0) -> str:
    return f"{100 * p:.{digits}f}%"


class Outs(NarratedScene):
    def construct(self):
        self.open_chapter("QUESTION ONE", Suit.HEARTS)
        self.count_hearts()
        self.shortcut()
        self.accuracy_chart()
        self.both_cards_warning()
        self.four_draws()

    # ------------------------------------------------------------------ #
    def count_hearts(self):
        table = HandTable(HERO, TURN_BOARD, pot=100)
        table.board.shift(LEFT * 0.68)
        slot = table.empty_slot()
        shown = VGroup(table.board, slot, table.hero, table.hero_name)
        with self.say("outs1") as b:
            self.play(FadeIn(shown), run_time=0.6)
            b.until("q")
            self.play(slot.animate.set_color(CHANCE), run_time=0.4)
            self.play(slot.animate(rate_func=there_and_back).scale(1.15), run_time=0.9)
        self.play(FadeOut(shown), run_time=0.4)

        seen = cards(f"{HERO} {TURN_BOARD}")
        deck = {c: mini_card(c, 0.86) for c in FULL_DECK}
        order = (Suit.HEARTS, Suit.SPADES, Suit.DIAMONDS, Suit.CLUBS)
        grid = VGroup(*[deck[Card(r, s)] for s in order for r in sorted(Rank, reverse=True)])
        grid.arrange_in_grid(4, 13, buff=0.13).move_to(UP * 1.35)
        hearts = [c for c in FULL_DECK if c.suit is Suit.HEARTS]
        seen_hearts = [c for c in hearts if c in seen]
        outs = [c for c in hearts if c not in seen]
        assert len(outs) == FLUSH_DRAW
        counter = serif("13", 120, CARD_RED).move_to(DOWN * 2.3 + LEFT * 1.6)
        counter_label = words("hearts in the deck", 36, MUTED).next_to(counter, RIGHT, buff=0.4)

        def recount(n, label, color=CARD_RED):
            new = serif(str(n), 120, color).move_to(DOWN * 2.3 + LEFT * 1.6)
            text = words(label, 36, MUTED).next_to(new, RIGHT, buff=0.4)
            return [FadeOut(self.counter, shift=UP * 0.3), FadeIn(new, shift=UP * 0.3),
                    FadeTransform(self.counter_label, text)], new, text

        with self.say("outs2") as b:
            self.play(LaggedStart(*[FadeIn(m, shift=DOWN * 0.1) for m in grid], lag_ratio=0.012), run_time=0.9)
            b.until("thirteen")
            self.play(*[deck[c].animate.set_opacity(0.18) for c in FULL_DECK if c not in hearts],
                      FadeIn(counter), FadeIn(counter_label), run_time=0.6)
            self.counter, self.counter_label = counter, counter_label
            b.until("see")
            marks = VGroup(*[cross(0.42, BAD, 7).move_to(deck[c]) for c in seen_hearts])
            anims, self.counter, self.counter_label = recount("13 − 4", "", CARD_RED)
            self.counter.set_x(0)
            self.play(LaggedStart(*[AnimationGroup(deck[c].animate.set_opacity(0.25), Create(m))
                                    for c, m in zip(seen_hearts, marks)], lag_ratio=0.3), *anims[:2],
                      FadeOut(counter_label), run_time=1.4)
            self.counter_label = VGroup()
            b.until("nine", 0.2)
            new = serif("9", 130, CHANCE).move_to(DOWN * 2.3 + LEFT * 1.0)
            text = words("cards that help you", 36, MUTED).next_to(new, RIGHT, buff=0.4)
            self.play(FadeOut(self.counter, shift=UP * 0.3), FadeIn(new, shift=UP * 0.3), FadeIn(text),
                      LaggedStart(*[deck[c].animate(rate_func=there_and_back).shift(UP * 0.16) for c in outs],
                                  lag_ratio=0.08), run_time=1.1)
            b.until("outs")
            label = serif("your outs", 52, CHANCE).next_to(new, RIGHT, buff=0.4)
            self.play(FadeOut(text, shift=UP * 0.2), FadeIn(label, shift=UP * 0.2), run_time=0.45)

        draw = Draw(FLUSH_DRAW, board_cards=4)
        frac = fraction(bold("9 outs", 44, CHANCE), bold("46 unseen cards", 44), buff=0.18).move_to(DOWN * 2.35 + LEFT * 2.4)
        equals = serif(f"= {percent(draw.chance, 1)}", 84, CHANCE).next_to(frac, RIGHT, buff=0.55)
        with self.say("outs3") as b:
            b.until("six", 0.4)
            self.play(*[deck[c].animate.set_opacity(0.95 if c in outs else 0.5) for c in FULL_DECK if c not in seen],
                      *[deck[c].animate.set_opacity(0.08) for c in seen], FadeOut(marks), run_time=0.8)
            b.until("frac", 0.3)
            self.play(FadeOut(VGroup(new, label)), FadeIn(frac), run_time=0.6)
            b.until("pct")
            self.sfx("good", 0.6)
            self.play(FadeIn(equals, shift=RIGHT * 0.2), run_time=0.5)
        self.clear_table(0.4)

    # ------------------------------------------------------------------ #
    def shortcut(self):
        turn, flop = Draw(FLUSH_DRAW, 4), Draw(FLUSH_DRAW, 3)
        one = VGroup(CardMob("Ah", 2.0), serif("≈ 2%", 80, CHANCE)).arrange(RIGHT, buff=0.6).shift(UP * 1.75)
        row = self.equation("9", "× 2", percent(turn.shortcut), percent(turn.chance, 1)).shift(DOWN * 1.35)
        head = tag("ONE CARD TO COME", CHANCE, 26).next_to(row, UP, buff=0.5)
        long_way = serif("9 ÷ 46 = ?", 96, MUTED)
        strike = Line(long_way.get_left() + LEFT * 0.3, long_way.get_right() + RIGHT * 0.3, color=BAD, stroke_width=9)
        with self.say("outs4") as b:
            self.play(FadeIn(long_way), run_time=0.4)
            self.play(Create(strike), run_time=0.5)
            b.until("short", 0.5)
            self.play(FadeOut(VGroup(long_way, strike)), run_time=0.35)
            self.deal(one[0])
            b.until("two")
            self.play(FadeIn(one[1], shift=LEFT * 0.2), run_time=0.4)
            b.until("times", 0.4)
            self.play(FadeIn(head), FadeIn(row.outs), FadeIn(row.factor, shift=LEFT * 0.2), run_time=0.6)
            b.until("eighteen")
            self.play(FadeIn(row.answer, shift=LEFT * 0.2), run_time=0.4)
            self.play(FadeIn(row.exact), run_time=0.5)

        top = VGroup(head, row)
        row2 = self.equation("9", "× 4", percent(flop.shortcut), percent(flop.chance, 1), TWO_CARDS)
        head2 = tag("TWO CARDS TO COME", TWO_CARDS, 26).next_to(row2, UP, buff=0.5)
        VGroup(head2, row2).move_to(DOWN * 1.75)
        with self.say("outs5") as b:
            self.play(FadeOut(one), top.animate.move_to(UP * 1.75), run_time=0.8)
            b.until("twocards", 0.2)
            self.play(FadeIn(head2), FadeIn(row2.outs), run_time=0.5)
            b.until("four")
            self.play(FadeIn(row2.factor, shift=LEFT * 0.2), run_time=0.4)
            b.until("tsix")
            self.play(FadeIn(row2.answer, shift=LEFT * 0.2), run_time=0.4)
            b.until("tfive", 0.6)
            self.play(FadeIn(row2.exact), run_time=0.4)
        self.clear_table(0.4)

    @staticmethod
    def equation(outs, factor, answer, exact, color=CHANCE):
        parts = VGroup(serif(outs, 96), serif(factor, 96), serif("=", 96, MUTED), serif(answer, 96, color))
        parts.arrange(RIGHT, buff=0.4)
        parts[2].align_to(parts[0].get_center() + DOWN * 0.2, DOWN)
        label = words("outs", 26, MUTED).next_to(parts[0], DOWN, buff=0.2)
        note = VGroup(words("exact answer", 26, MUTED), bold(exact, 44, IVORY)).arrange(DOWN, buff=0.12)
        note.next_to(parts, RIGHT, buff=0.9)
        group = VGroup(parts, label, note).move_to(ORIGIN)
        group.outs, group.factor = VGroup(parts[0], label), parts[1]
        group.answer, group.exact = parts[2:], note
        return group

    # ------------------------------------------------------------------ #
    def accuracy_chart(self):
        x0, y0, w, h = -6.0, -2.7, 8.6, 5.5
        max_outs, max_p = 16, 0.65
        at = lambda outs, p: np.array([x0 + w * outs / max_outs, y0 + h * p / max_p, 0])
        gridlines = VGroup(*[Line(at(0, p), at(max_outs, p), color=LINE, stroke_width=1, stroke_opacity=0.55)
                             for p in np.arange(0, 0.61, 0.1)])
        ylab = VGroup(*[words(percent(p), 22, MUTED).next_to(at(0, p), LEFT, buff=0.18) for p in np.arange(0, 0.61, 0.1)])
        xlab = VGroup(*[words(str(n), 22, MUTED).next_to(at(n, 0), DOWN, buff=0.18) for n in range(2, 17, 2)])
        xname = words("number of outs", 26, MUTED).next_to(xlab, DOWN, buff=0.2)
        title = serif("The rule of 2 and 4", 50).to_edge(UP, buff=0.35)

        series = VGroup()
        for board, color, name in ((4, CHANCE, "one card to come"), (3, TWO_CARDS, "two cards to come")):
            k = Draw(1, board).cards_to_come * 2 / 100
            line = Line(at(0, 0), at(max_outs, k * max_outs), color=color, stroke_width=5, stroke_opacity=0.75)
            dots = VGroup(*[Dot(at(n, Draw(n, board).chance), radius=0.085, color=color).set_stroke(NIGHT, 2) for n in range(1, 17)])
            label = VGroup(bold(name, 26, color), words(f"outs × {int(k * 100)}", 24, MUTED)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            label.next_to(at(max_outs, k * max_outs), RIGHT, buff=0.25)
            series.add(VGroup(line, dots, label))
        legend = VGroup(VGroup(Dot(radius=0.085, color=IVORY), words("exact", 24)).arrange(RIGHT, buff=0.15),
                        VGroup(Line(ORIGIN, RIGHT * 0.5, stroke_width=5), words("shortcut", 24)).arrange(RIGHT, buff=0.15))
        legend.arrange(RIGHT, buff=0.6).move_to(at(3.4, 0.57))
        with self.say("outs6", gap=0.5) as b:
            b.until("rule", 0.3)
            self.play(FadeIn(title), FadeIn(gridlines), FadeIn(ylab), FadeIn(xlab), FadeIn(xname), run_time=0.8)
            b.until("dots", 0.3)
            self.play(FadeIn(legend[0]), *[LaggedStart(*[GrowFromCenter(d) for d in s[1]], lag_ratio=0.06) for s in series], run_time=1.3)
            b.until("lines")
            self.play(FadeIn(legend[1]), *[Create(s[0]) for s in series], *[FadeIn(s[2]) for s in series], run_time=1.0)
            b.until("over", 0.9)
            focus = at(13.2, 0.51)
            self.play(self.zoom(focus, 6.6, 1.2))
            n = 15
            gap = Line(at(n, Draw(n, 3).chance), at(n, Draw(n, 3).shortcut), color=PRICE, stroke_width=8)
            note = bold(f"{percent(Draw(n, 3).shortcut)} vs {percent(Draw(n, 3).chance)}", 20, PRICE).next_to(gap, LEFT, buff=0.12)
            note.shift(UP * 0.2)
            self.play(Create(gap), FadeIn(note), run_time=0.6)
        self.play(self.pull_back(0.9))
        self.clear_table(0.4)

    # ------------------------------------------------------------------ #
    def both_cards_warning(self):
        boxes = VGroup(panel(6, 5.0), panel(6, 5.0)).arrange(RIGHT, buff=0.5)

        def side(box, title, times, note, color, prices):
            t = serif(title, 40).move_to(box).shift(UP * 1.8)
            slots = VGroup(*[CardMob(None, 1.5) for _ in range(2)]).arrange(RIGHT, buff=1.0).move_to(box).shift(UP * 0.35)
            pay = VGroup(*[chips(25, "you", 0.55).next_to(slots[i], LEFT, buff=0.12) for i in range(prices)])
            f = serif(times, 72, color).move_to(box).shift(DOWN * 1.2)
            n = words(note, 26, MUTED).next_to(f, DOWN, buff=0.2)
            return VGroup(t, slots, pay, f, n)
        allin = side(boxes[0], "They're all in", "× 4", "one price, two cards", TWO_CARDS, 1)
        normal = side(boxes[1], "A normal bet", "× 2", "then you may pay again", CHANCE, 2)
        normal[0].align_to(allin[0], UP)
        with self.say("outs7") as b:
            b.until("warn", 0.3)
            self.play(FadeIn(boxes), FadeIn(allin[:2]), run_time=0.5)
            b.until("allin", 0.5)
            self.sfx("chips", 0.7)
            self.play(FadeIn(allin[2]), FadeIn(allin[3:], shift=UP * 0.2), run_time=0.5)
            self.hold(0.8)
            self.play(FadeIn(normal[:2]), run_time=0.5)
            self.sfx("chips", 0.7)
            self.play(LaggedStart(*[FadeIn(p, shift=DOWN * 0.3) for p in normal[2]], lag_ratio=0.8), FadeIn(normal[3:]), run_time=1.1)
        self.clear_table(0.4)

    # ------------------------------------------------------------------ #
    def four_draws(self):
        draws = [("f", "Flush draw", "6h 5h", "Kh 9h 2c", FLUSH_DRAW), ("o", "Open-ended straight", "9s 8d", "7c 6h Ks", OPEN_ENDED),
                 ("v", "Two overcards", "As Kd", "8c 5h 2d", TWO_OVERCARDS), ("g", "Gutshot", "Td 9d", "7c 6s 2h", GUTSHOT)]
        rows = VGroup()
        for _, name, hole, flop, outs in draws:
            hand = VGroup(*[mini_card(c, 0.86) for c in cards(hole)]).arrange(RIGHT, buff=0.08)
            board = VGroup(*[mini_card(c, 0.86) for c in cards(flop)]).arrange(RIGHT, buff=0.08)
            row = VGroup(bold(name, 32), VGroup(hand, board).arrange(RIGHT, buff=0.35), serif(str(outs), 72, CHANCE),
                         words(f"{outs * 2}%", 34, CHANCE), words(f"{outs * 4}%", 34, TWO_CARDS))
            for m in row[1:]:
                m.set_y(0)
            rows.add(row)
        rows.arrange(DOWN, buff=0.5).shift(DOWN * 0.45)
        for row in rows:
            row[0].align_to(LEFT * 6.4, LEFT)
            for m, x in zip(row[1:], (0.45, 3.35, 4.8, 6.2)):
                m.set_x(x)
        heads = VGroup(*[bold(t, 24, MUTED).move_to([x, rows.get_top()[1] + 0.55, 0])
                         for t, x in (("OUTS", 3.35), ("× 2", 4.8), ("× 4", 6.2))])
        with self.say("outs8", gap=0.9) as b:
            self.play(FadeIn(heads), *[FadeIn(r[0]) for r in rows], run_time=0.5)
            for (mark, *_), row in zip(draws, rows):
                b.until(mark)
                self.sfx("card", 0.7)
                self.play(FadeIn(row[1:], shift=RIGHT * 0.3), run_time=0.5)
        self.wait(0.6)
        self.clear_table(0.5)
