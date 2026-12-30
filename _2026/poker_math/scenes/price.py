"""Question two: what does it cost?"""
from manim import *

from domain.cards import Suit
from domain.chances import FLUSH_DRAW, Draw
from domain.pricing import Bet
from studio.mobjects import *
from studio.scene import NarratedScene
from studio.theme import *

from scenes.opening import HERO, TURN_BOARD
from scenes.outs import percent

DRAW = Draw(FLUSH_DRAW, board_cards=4)
CHANCE_NOW = DRAW.chance
BIG, SMALL = Bet(pot=100, amount=50), Bet(pot=100, amount=25)


def ledger(results: list[int], size: float = 36) -> VGroup:
    """A row of wins and losses that visibly cancels out."""
    row = VGroup()
    for r in results:
        color = GOOD if r > 0 else BAD
        box = RoundedRectangle(width=1.75, height=1.05, corner_radius=0.14, stroke_color=color, stroke_width=2.5,
                               fill_color=PANEL, fill_opacity=0.9)
        row.add(VGroup(box, money(r, size, color, sign=True).move_to(box)))
    return row.arrange(RIGHT, buff=0.25)


class Price(NarratedScene):
    def construct(self):
        self.open_chapter("QUESTION TWO", Suit.DIAMONDS)
        self.share_of_the_pot()
        self.compare()
        self.expected_value()
        self.price_curve()

    # ------------------------------------------------------------------ #
    def share_of_the_pot(self):
        table = HandTable(HERO, TURN_BOARD, pot=100, bet=50)
        with self.say("price1") as b:
            self.play(FadeIn(table), run_time=0.5)
            b.until("q")
            self.play(table.bet.animate(rate_func=there_and_back).scale(1.2), run_time=0.9)
        self.play(FadeOut(table), run_time=0.35)

        # four equal stacks of $50: two were there, one is theirs, one is yours
        stacks = VGroup(*[chips(50, o, 1.15) for o in ("pot", "pot", "them", "you")]).arrange(RIGHT, buff=0.75)
        stacks.move_to(UP * 0.9)
        labels = VGroup(
            VGroup(money(100, 48), words("already there", 26, MUTED)).arrange(DOWN, buff=0.12).next_to(stacks[:2], DOWN, buff=0.35),
            VGroup(money(50, 48, "#EF8A80"), words("they bet", 26, MUTED)).arrange(DOWN, buff=0.12).next_to(stacks[2], DOWN, buff=0.35),
            VGroup(money(50, 48, PRICE), words("you call", 26, MUTED)).arrange(DOWN, buff=0.12).next_to(stacks[3], DOWN, buff=0.35),
        )
        brace = Brace(labels, DOWN, color=MUTED, buff=0.25)
        total = VGroup(serif("$200", 64), words("final pot", 28, MUTED)).arrange(RIGHT, buff=0.3).next_to(brace, DOWN, buff=0.2)
        quarter = serif("¼ is yours", 60, PRICE)
        with self.say("price2") as b:
            b.until("pot")
            self.sfx("chips")
            self.play(FadeIn(stacks[:2], shift=DOWN * 0.8), FadeIn(labels[0]), run_time=0.6)
            b.until("bet")
            self.sfx("chips")
            self.play(FadeIn(stacks[2], shift=DOWN * 0.8), FadeIn(labels[1]), run_time=0.6)
            b.until("call")
            self.sfx("chips")
            self.play(FadeIn(stacks[3], shift=UP * 0.8), FadeIn(labels[2]), run_time=0.6)
            b.until("final", 0.4)
            self.play(GrowFromCenter(brace), FadeIn(total), run_time=0.6)
            b.until("quarter", 0.1)
            quarter.next_to(stacks, UP, buff=0.45)
            self.play(stacks[:3].animate.set_opacity(0.25), FadeIn(quarter, shift=UP * 0.2), run_time=0.6)
        self.clear_table(0.4)

        rounds = ledger([-50, -50, -50, 150]).shift(UP * 1.0)
        zero = VGroup(words("adds up to", 34, MUTED), serif("$0", 72)).arrange(RIGHT, buff=0.35).next_to(rounds, DOWN, buff=0.6)
        rule = serif("Pay for ¼ of the pot, win ¼ of the time", 44).shift(UP * 2.9)
        name = serif("pot odds", 84, PRICE).shift(DOWN * 2.6)
        with self.say("price3") as b:
            self.play(FadeIn(rule), run_time=0.5)
            b.until("win", 0.3)
            for i, cell in enumerate(rounds):
                self.sfx("fold" if i < 3 else "chips", 0.6)
                self.play(FadeIn(cell, shift=UP * 0.2), run_time=0.36)
            self.play(FadeIn(zero), run_time=0.4)
            b.until("odds")
            self.play(FadeIn(name, scale=1.1), run_time=0.5)
        self.clear_table(0.4)

        left = serif("price  =", 60, PRICE)
        frac = fraction(serif("what you call", 52, PRICE), serif("the pot after you call", 52), buff=0.24)
        formula = VGroup(left, frac).arrange(RIGHT, buff=0.5).shift(UP * 0.6)
        numbers = VGroup(fraction(bold("$50", 48, PRICE), bold("$200", 48), buff=0.18), serif("= 25%", 80, PRICE)).arrange(RIGHT, buff=0.5).shift(DOWN * 2.3)
        with self.say("price4", gap=0.9) as b:
            self.play(FadeIn(left), run_time=0.4)
            b.until("a")
            self.play(FadeIn(frac[0], shift=DOWN * 0.15), run_time=0.45)
            b.until("b", 0.35)
            self.play(Create(frac[1]), FadeIn(frac[2], shift=UP * 0.15), run_time=0.5)
            self.hold(b.left - 0.6)
            self.play(FadeIn(numbers), run_time=0.6)
        self.wait(0.4)
        self.clear_table(0.4)

    # ------------------------------------------------------------------ #
    def compare(self):
        meter = PriceMeter(10.4, 0.9, top=0.5).shift(DOWN * 0.9)
        bar, line = meter.bar(CHANCE_NOW), meter.line(BIG.price)
        chance_tag = VGroup(words("your chance", 28, CHANCE), serif(percent(CHANCE_NOW), 56, CHANCE)).arrange(RIGHT, buff=0.3)
        chance_tag.next_to(meter.track, UP, buff=0.75).align_to(meter.track, LEFT)
        price_tag = self.price_tag(line, BIG.price).set_y(chance_tag.get_y())
        hand = card_row(HERO, 1.7)
        bet = VGroup(words("the bet", 26, MUTED), money(50, 60, PRICE)).arrange(DOWN, buff=0.1)
        header = VGroup(hand, bet).arrange(RIGHT, buff=0.9).shift(UP * 2.6)
        fold = serif("FOLD", 84, BAD).shift(DOWN * 2.9)
        with self.say("price5", gap=0.6) as b:
            self.play(FadeIn(meter), FadeIn(header), run_time=0.5)
            b.until("twenty", 0.4)
            self.play(GrowFromEdge(bar, LEFT), FadeIn(chance_tag), run_time=0.7)
            b.until("tfive", 0.3)
            self.play(FadeIn(line, shift=DOWN * 0.3), FadeIn(price_tag), run_time=0.5)
            b.until("fold")
            self.sfx("fold")
            self.play(FadeIn(fold, scale=1.4), run_time=0.4)
        call = serif("CALL", 84, GOOD).move_to(fold)
        with self.say("price6", gap=0.8) as b:
            new_bet = money(25, 60, PRICE).move_to(bet[1])
            self.play(FadeOut(fold), run_time=0.3)
            b.until("small")
            self.play(FadeOut(bet[1], shift=UP * 0.2), FadeIn(new_bet, shift=UP * 0.2), run_time=0.5)
            b.until("onefifty")
            sum_ = VGroup(*[bold(t, 34, c) for t, c in (("$25", PRICE), ("of", MUTED), ("$150", IVORY))]).arrange(RIGHT, buff=0.18)
            sum_.next_to(header, RIGHT, buff=0.7)
            self.play(FadeIn(sum_), run_time=0.4)
            b.until("seventeen", 0.7)
            line2 = meter.line(SMALL.price)
            price2 = self.price_tag(line2, SMALL.price).align_to(price_tag, LEFT).set_y(chance_tag.get_y())
            self.play(Transform(line, line2), FadeTransform(price_tag, price2), run_time=0.9)
            b.until("bargain")
            extra = Rectangle(width=meter.x_of(CHANCE_NOW)[0] - meter.x_of(SMALL.price)[0], height=bar.height, stroke_width=0,
                              fill_color=GOOD, fill_opacity=1)
            extra.move_to((meter.x_of(CHANCE_NOW) + meter.x_of(SMALL.price)) / 2)
            self.sfx("good")
            self.play(FadeIn(extra), FadeIn(call, scale=1.4), run_time=0.45)
        self.clear_table(0.4)

    @staticmethod
    def price_tag(line, price):
        t = VGroup(words("the price", 28, PRICE), serif(percent(price), 56, PRICE)).arrange(RIGHT, buff=0.3)
        return t.next_to(line, UP, buff=0.24).shift(RIGHT * 1.5)

    # ------------------------------------------------------------------ #
    def expected_value(self):
        win = VGroup(serif("how often you win", 40, CHANCE), serif("×", 40, MUTED), serif("what you win", 40, GOOD)).arrange(RIGHT, buff=0.3)
        lose = VGroup(serif("how often you lose", 40, CHANCE), serif("×", 40, MUTED), serif("what you lose", 40, BAD)).arrange(RIGHT, buff=0.3)
        minus = serif("−", 60, MUTED)
        formula = VGroup(win, minus, lose).arrange(DOWN, buff=0.3).shift(UP * 1.7)
        name = serif("expected value", 72, PRICE).shift(DOWN * 0.6)
        with self.say("ev1") as b:
            b.until("dollar", 0.2)
            self.hold(0.6)
            self.play(FadeIn(win, shift=UP * 0.2), run_time=0.7)
            b.until("minus")
            self.play(FadeIn(minus), FadeIn(lose, shift=UP * 0.2), run_time=0.7)
            b.until("ev", 0.2)
            self.play(FadeIn(name, scale=1.08), run_time=0.5)

        def column(bet, x):
            ev = bet.call_ev(CHANCE_NOW)
            color = GOOD if ev > 0 else BAD
            k = 0.16
            bar = Rectangle(width=1.7, height=abs(ev) * k, stroke_width=0, fill_color=color, fill_opacity=0.95)
            bar.next_to([x, 0.6, 0], UP if ev > 0 else DOWN, buff=0)
            value = serif(f"{'+' if ev > 0 else '−'}${abs(ev):.2f}", 60, color)
            value.next_to(bar, RIGHT, buff=0.35)
            # exact fractions, so anyone checking the sum gets the figure on screen
            wins, loses = f"{DRAW.outs}/{DRAW.unseen}", f"{DRAW.unseen - DRAW.outs}/{DRAW.unseen}"
            sums = words(f"{wins} × ${bet.pot + bet.amount:.0f}  −  {loses} × ${bet.amount:.0f}", 28, MUTED)
            head = VGroup(words("calling", 28, MUTED), money(bet.amount, 48, PRICE)).arrange(RIGHT, buff=0.2).move_to([x + 0.6, 3.3, 0])
            sums.next_to(head, DOWN, buff=0.25)
            out = VGroup(head, sums, bar, value)
            out.ev = ev
            return out
        big, small = column(BIG, -4.0), column(SMALL, 2.3)
        base = Line([-6.4, 0.6, 0], [6.4, 0.6, 0], color=MUTED, stroke_width=3)
        with self.say("ev2") as b:
            self.play(FadeOut(VGroup(formula, name)), run_time=0.35)
            self.play(Create(base), FadeIn(big[:2]), run_time=0.4)
            self.play(GrowFromEdge(big[2], UP), FadeIn(big[3]), run_time=0.8)
            b.until("small", 0.8)
            self.play(FadeIn(small[:2]), run_time=0.4)
            self.play(GrowFromEdge(small[2], DOWN), FadeIn(small[3]), run_time=0.7)

        times = ValueTracker(1)
        leak = always_redraw(lambda: serif(f"−${abs(big.ev) * times.get_value():,.0f}", 96, BAD).move_to(DOWN * 0.2))
        count = always_redraw(lambda: words(f"after {times.get_value():,.0f} calls like that", 34, MUTED).move_to(DOWN * 1.4))
        head = serif("It feels like bad luck.", 56).move_to(UP * 2.2)
        with self.say("ev3") as b:
            self.play(FadeOut(VGroup(small, base, big)), run_time=0.4)
            self.play(FadeIn(leak), FadeIn(count), run_time=0.3)
            self.play(times.animate.set_value(100), run_time=max(1.5, b.left - 2.2), rate_func=rate_functions.ease_in_out_sine)
            self.play(FadeIn(head, shift=DOWN * 0.2), run_time=0.5)
        self.clear_table(0.4)

    # ------------------------------------------------------------------ #
    def price_curve(self):
        x0, y0, w, h = -5.6, -2.7, 8.0, 5.4
        max_b, max_p = 3.0, 0.6
        at = lambda b, p: np.array([x0 + w * b / max_b, y0 + h * p / max_p, 0])
        gridlines = VGroup(*[Line(at(0, p), at(max_b, p), color=LINE, stroke_width=1, stroke_opacity=0.55) for p in np.arange(0, 0.45, 0.1)])
        ylab = VGroup(*[words(percent(p), 22, MUTED).next_to(at(0, p), LEFT, buff=0.18) for p in np.arange(0, 0.55, 0.1)])
        xlab = VGroup(*[words(t, 22, MUTED).next_to(at(b, 0), DOWN, buff=0.18) for b, t in ((0.5, "½ pot"), (1, "pot"), (2, "2× pot"), (3, "3× pot"))])
        xname = words("size of their bet", 26, MUTED).next_to(xlab, DOWN, buff=0.18)
        yname = bold("the price: how often you must win", 26, PRICE).next_to(at(0, 0.6), RIGHT, buff=0.0).shift(UP * 0.05)
        curve = ParametricFunction(lambda b: at(b, Bet(1, b).price if b else 0), t_range=[0, max_b, 0.02], color=PRICE, stroke_width=6)
        sizes = [("q", 0.25, "¼ pot"), ("h", 0.5, "½ pot"), ("f", 1.0, "full pot"), ("d", 2.0, "2× pot")]
        table = VGroup()
        for _, b_, name in sizes:
            row = VGroup(words(name, 32), serif(percent(Bet(1, b_).price), 48, PRICE))
            row[0].align_to(RIGHT * 3.45, LEFT)
            row[1].align_to(RIGHT * 6.75, RIGHT)
            table.add(row)
        table.arrange(DOWN, buff=0.55)
        for row in table:
            row[0].align_to(RIGHT * 3.45, LEFT)
            row[1].align_to(RIGHT * 6.75, RIGHT)
        table.shift(DOWN * 0.2)
        with self.say("price7") as b:
            self.play(FadeIn(VGroup(gridlines, ylab, xlab, xname, yname)), run_time=0.6)
            self.play(Create(curve), run_time=max(0.8, b.left_until("q") - 0.2))
            for (mark, b_, _), row in zip(sizes, table):
                b.until(mark)
                dot = Dot(at(b_, Bet(1, b_).price), radius=0.12, color=IVORY).set_stroke(PRICE, 4)
                self.play(GrowFromCenter(dot), FadeIn(row, shift=LEFT * 0.2), run_time=0.4)
        wall = DashedLine(at(0, 0.5), at(max_b, 0.5), color=IVORY, stroke_width=3)
        note = words("never gets here", 26, IVORY).next_to(at(max_b, 0.5), UL, buff=0.12)
        with self.say("price8", gap=0.9) as b:
            b.until("never", 0.4)
            self.play(Create(wall), FadeIn(note), run_time=0.7)
            b.until("beat", 0.3)
            self.play(Indicate(curve, 1.02, color=IVORY), run_time=0.9)
        self.clear_table(0.5)
