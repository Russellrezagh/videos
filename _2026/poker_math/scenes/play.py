"""From maths to habits, practice hands, and the long run."""
from manim import *

from domain.cards import Suit, cards
from domain.chances import FLUSH_AND_STRAIGHT_DRAW, FLUSH_DRAW, GUTSHOT, OPEN_ENDED, TWO_OVERCARDS, Draw
from domain.games import BentCoin, repeated_decision
from domain.pricing import Bet
from domain.ranges import Range, StartingHand
from studio.mobjects import *
from studio.scene import NarratedScene
from studio.theme import *

from scenes.opening import HERO, TURN_BOARD
from scenes.outs import TWO_CARDS, percent
from scenes.price import CHANCE_NOW, SMALL
from scenes.ranges import HandGrid

PAIRS = "AA KK QQ JJ TT 99 88 77 66 55 44 33 22".split()
BIG_CARDS = "AKo AQo AJo ATo KQo KJo KTo QJo QTo JTo AKs AQs AJs ATs KQs KJs KTs QJs QTs JTs".split()
SUITED = "A9s A8s A7s A6s A5s A4s A3s A2s K9s Q9s J9s T9s T8s 98s 97s 87s 76s 65s".split()


class Habits(NarratedScene):
    def construct(self):
        self.open_chapter("PLAYING BETTER", Suit.CLUBS)
        self.list_of_five()
        self.fewer_hands()
        self.act_last()
        self.bet_not_call()
        self.bankroll()
        self.tilt()

    def badge(self, number, text):
        b = VGroup(serif(number, 50, PRICE), serif(text, 46)).arrange(RIGHT, buff=0.35).to_corner(UL, buff=0.5)
        return b

    def list_of_five(self):
        names = ("Play fewer hands", "Act last", "Bet, don't just call", "Never risk too much", "Stop when you're angry")
        rows = VGroup(*[VGroup(serif(str(i + 1), 64, PRICE), serif(n, 50)).arrange(RIGHT, buff=0.6) for i, n in enumerate(names)])
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        with self.say("habit0") as b:
            b.until("five", 0.3)
            self.play(LaggedStart(*[FadeIn(r[0], shift=RIGHT * 0.3) for r in rows], lag_ratio=0.25), run_time=1.3)
            self.play(LaggedStart(*[FadeIn(r[1], shift=RIGHT * 0.2) for r in rows], lag_ratio=0.15), run_time=1.2)
        self.clear_table(0.4)

    def fewer_hands(self):
        head = self.badge("1", "Play fewer hands")
        grid = HandGrid(0.5).move_to(LEFT * 3.2 + DOWN * 0.55)
        playable = Range.of(*PAIRS, *BIG_CARDS, *SUITED)
        share = playable.share_of_all_hands
        assert 0.22 < share < 0.27
        side = RIGHT * 3.9
        big = VGroup(serif("1 in 4", 100, CHANCE), words("hands worth playing", 32, MUTED)).arrange(DOWN, buff=0.25).move_to(side + UP * 1.0)
        labels = VGroup(*[bold(t, 34, c) for t, c in (("pairs", PRICE), ("big cards", CHANCE), ("suited and connected", TWO_CARDS))])
        labels.arrange(DOWN, buff=0.28).move_to(side + DOWN * 1.7)
        note = words("a rough guide, not a rule", 22, MUTED).to_corner(DR, buff=0.45)
        hands = lambda names: [StartingHand.parse(n) for n in names]
        with self.say("habit1") as b:
            self.play(FadeIn(head), FadeIn(grid), run_time=0.6)
            b.until("three", 0.4)
            self.play(*[t.animate.set_opacity(0.3) for h, t in grid.cells.items() if h not in playable.weights], FadeIn(big), run_time=0.8)
            for mark, names, color, label in (("pairs", PAIRS, PRICE, labels[0]), ("big", BIG_CARDS, CHANCE, labels[1]),
                                              ("connect", SUITED, TWO_CARDS, labels[2])):
                b.until(mark, 0.3 if mark != "connect" else 0.9)
                self.play(*grid.paint_groups({color: hands(names)}), FadeIn(label), run_time=0.5)
            self.play(FadeIn(note), run_time=0.3)
        self.clear_table(0.4)

    def act_last(self):
        head = self.badge("2", "Act last")
        table = Ellipse(width=6.8, height=3.7, stroke_color="#6B4A2B", stroke_width=14, fill_color="#1D5A45", fill_opacity=1).shift(DOWN * 0.55)
        names = [("first to act", 0.15), ("", 0.19), ("", 0.26), ("button", 0.43)]
        spots = [np.array([-4.9, -1.9, 0]), np.array([-4.3, 1.35, 0]), np.array([1.2, 2.15, 0]), np.array([4.6, 0.4, 0])]
        blinds = [np.array([3.7, -2.6, 0]), np.array([-0.4, -3.1, 0])]
        seats, figures = VGroup(), VGroup()
        for (label, share), p in zip(names, spots):
            who = player("", MUTED, 1.15)[0].move_to(p)
            tag_ = serif(percent(share), 44, PRICE).next_to(who, RIGHT, buff=0.2)
            name = words(label, 24, MUTED).next_to(who, DOWN, buff=0.12)
            seats.add(VGroup(tag_, name))
            figures.add(who)
        for p in blinds:
            figures.add(player("", LINE, 1.15)[0].move_to(p))
        dealer = VGroup(Circle(radius=0.24, stroke_width=0, fill_color=IVORY, fill_opacity=1), serif("D", 26, NIGHT)).move_to([2.75, 0.15, 0])
        view = CurvedArrow(spots[0] + UP * 0.75 + RIGHT * 0.5, spots[3] + LEFT * 0.8 + UP * 0.1, angle=-1.0, color=CHANCE, stroke_width=5)
        see = bold("sees everyone else decide first", 28, CHANCE).move_to(DOWN * 0.75)
        with self.say("habit2") as b:
            self.play(FadeIn(head), FadeIn(table), FadeIn(figures), run_time=0.6)
            b.until("last", 0.2)
            self.play(FadeIn(dealer, scale=1.5), figures[3].animate.set_fill(PRICE), run_time=0.5)
            self.hold(0.5)
            self.play(Create(view), FadeIn(see), run_time=1.0)
            b.until("early", 0.3)
            self.play(FadeOut(view), FadeOut(see), FadeIn(seats[0]), run_time=0.5)
            b.until("button", 1.3)
            self.play(LaggedStart(*[FadeIn(s) for s in seats[1:]], lag_ratio=0.4), run_time=1.3)
            self.play(seats[3][0].animate(rate_func=there_and_back).scale(1.25), run_time=0.6)
        self.clear_table(0.4)

    def bet_not_call(self):
        head = self.badge("3", "Bet, don't just call")
        bet = VGroup(serif("Bet", 72, PRICE), VGroup(*[VGroup(check(0.4), bold(t, 34)).arrange(RIGHT, buff=0.3) for t in ("best hand", "they fold")])
                     .arrange(DOWN, buff=0.35, aligned_edge=LEFT)).arrange(RIGHT, buff=1.1).move_to(UP * 0.7)
        call = VGroup(serif("Call", 72, MUTED), VGroup(check(0.4), bold("best hand", 34)).arrange(RIGHT, buff=0.3)).arrange(RIGHT, buff=1.1).move_to(DOWN * 1.8)
        call.align_to(bet, LEFT)
        call[1].align_to(bet[1], LEFT)
        with self.say("habit3") as b:
            self.play(FadeIn(head), run_time=0.4)
            b.until("bet", 0.2)
            self.play(FadeIn(bet[0]), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in bet[1]], lag_ratio=0.6), run_time=1.2)
            self.hold(b.left - 2.0)
            self.play(FadeIn(call), run_time=0.5)
        self.clear_table(0.4)

    def bankroll(self):
        coin = BentCoin(0.55)
        best, ruin = coin.best_fraction, coin.ruin_fraction
        head = self.badge("4", "Never risk too much")
        x0, w, y0, unit = -5.6, 11.0, 0.35, 310.0
        max_f = 0.3
        at = lambda f, g: np.array([x0 + w * f / max_f, y0 + unit * g, 0])
        axis = Line(at(0, 0), at(max_f, 0), color=MUTED, stroke_width=3)
        ticks = VGroup(*[words(percent(f), 24, MUTED).next_to(at(f, 0), DOWN, buff=0.18) for f in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3)])
        name = words("share of your money bet each time", 26, MUTED).move_to([0, -3.55, 0])
        ylab = VGroup(bold("your money grows", 26, GOOD).move_to(at(0.1, 0.0021)), bold("your money shrinks", 26, BAD).move_to(at(0.192, -0.0072)))
        piece = lambda a, b_, c: ParametricFunction(lambda f: at(f, coin.growth(f)), t_range=[a, b_, 0.002], color=c, stroke_width=7)
        up, down = piece(0, ruin, GOOD), piece(ruin, 0.285, BAD)
        peak = VGroup(Dot(at(best, coin.growth(best)), radius=0.13, color=IVORY), bold("10%: fastest growth", 30, IVORY))
        peak[1].next_to(peak[0], UP, buff=0.22)
        edge = VGroup(Dot(at(ruin, 0), radius=0.13, color=BAD), bold("past 20%: you go broke", 30, BAD))
        edge[1].next_to(edge[0], UR, buff=0.12)
        little = VGroup(Circle(radius=0.4, stroke_color="#FFE1A0", stroke_width=3, fill_color=PRICE, fill_opacity=1), serif("H", 36, "#6E4A0B"),)
        little = VGroup(little, words("55% to win", 28, MUTED).next_to(little, RIGHT, buff=0.25)).to_corner(UR, buff=0.5)
        with self.say("habit4", gap=0.3) as b:
            self.play(FadeIn(head), run_time=0.4)
            b.until("coin", 0.3)
            self.play(FadeIn(little), run_time=0.4)
            b.until("curve", 0.4)
            self.play(Create(axis), FadeIn(ticks), FadeIn(name), run_time=0.6)
            self.play(Create(up), run_time=max(1.2, b.left_until("peak") - 0.4), rate_func=linear)
            b.until("peak")
            self.sfx("good", 0.6)
            self.play(FadeIn(peak), run_time=0.4)
            b.until("ruin", 0.4)
            self.play(FadeIn(edge), run_time=0.4)
            self.play(Create(down), FadeIn(ylab), run_time=1.2)
        self.play(FadeOut(VGroup(axis, ticks, name, ylab, up, down, peak, edge, little)), run_time=0.4)
        blocks = VGroup(*[RoundedRectangle(width=1.0, height=1.0, corner_radius=0.12, stroke_width=0, fill_color=LINE, fill_opacity=0.8) for _ in range(20)])
        blocks.arrange_in_grid(2, 10, buff=0.16).shift(UP * 0.35)
        label = words("your poker money, in 20 parts", 32, MUTED).next_to(blocks, UP, buff=0.4)
        one = serif("bring one", 56, PRICE).next_to(blocks, DOWN, buff=0.45)
        never = bold("and never money you need", 32, BAD).next_to(one, DOWN, buff=0.35)
        with self.say("habit4b") as b:
            self.play(FadeIn(blocks), FadeIn(label), run_time=0.5)
            b.until("fivep")
            self.play(blocks[0].animate.set_fill(PRICE, 1), FadeIn(one), run_time=0.5)
            b.until("need", 1.2)
            self.play(FadeIn(never), run_time=0.4)
        self.clear_table(0.4)

    def tilt(self):
        head = self.badge("5", "Stop when you're angry")
        word = serif("TILT", 210, BAD).shift(DOWN * 0.1)
        note = words("playing with your feelings instead of the math", 32, MUTED).shift(DOWN * 2.6)
        with self.say("habit5", gap=0.6) as b:
            self.play(FadeIn(head), run_time=0.4)
            b.until("tilt", 0.5)
            self.play(FadeIn(word), run_time=0.35)
            self.sfx("fold")
            self.play(Rotate(word, -13 * DEGREES, about_point=word.get_corner(DR), rate_func=rate_functions.ease_out_bounce), run_time=0.9)
            self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        self.clear_table(0.5)


class FiveSeconds(NarratedScene):
    def construct(self):
        self.open_chapter("PUT IT TOGETHER", Suit.DIAMONDS)
        self.checklist()
        with self.say("quiz0", gap=0.2) as b:
            title = serif("Three hands", 88)
            self.play(FadeIn(title, scale=0.95), run_time=0.5)
            b.until("pause")
            pause = words("pause the video if you need to", 34, MUTED).next_to(title, DOWN, buff=0.5)
            self.play(FadeIn(pause), run_time=0.4)
        self.clear_table(0.4)
        self.hand_one()
        self.hand_two()
        self.hand_three()

    def checklist(self):
        boxes = VGroup(*[panel(4.1, 3.0) for _ in range(3)]).arrange(RIGHT, buff=0.35).shift(UP * 1.35)
        items = [("1", "What could", "they have?", IVORY), ("2", "How often", "will I win?", CHANCE), ("3", "What's", "the price?", PRICE)]
        inside = VGroup(*[VGroup(serif(n, 48, MUTED), lines(a, c, size=40, make=serif, color=col, buff=0.16)).arrange(DOWN, buff=0.3).move_to(box)
                          for (n, a, c, col), box in zip(items, boxes)])
        good = VGroup(bold("chance", 40, CHANCE), bold(">", 40, MUTED), bold("price", 40, PRICE), serif("call or raise", 48, GOOD)).arrange(RIGHT, buff=0.35)
        bad = VGroup(bold("chance", 40, CHANCE), bold("<", 40, MUTED), bold("price", 40, PRICE), serif("fold, or bluff", 48, BAD)).arrange(RIGHT, buff=0.35)
        VGroup(good, bad).arrange(DOWN, buff=0.5, aligned_edge=LEFT).shift(DOWN * 2.2)
        with self.say("five1", gap=0.8) as b:
            b.until("a", 0.3)
            self.play(LaggedStart(*[FadeIn(x) for x in boxes], lag_ratio=0.2), run_time=0.8)
            for mark, content in zip("bcd", inside):
                b.until(mark, 0.3)
                self.play(FadeIn(content, shift=UP * 0.2), run_time=0.4)
            b.until("call", 1.0)
            self.play(FadeIn(good, shift=RIGHT * 0.2), run_time=0.5)
            b.until("fold", 0.8)
            self.play(FadeIn(bad, shift=RIGHT * 0.2), run_time=0.5)
        self.clear_table(0.4)

    # ------------------------------------------------------------------ #
    def countdown(self, seconds: int = 4):
        """A quiet pause for the viewer to answer."""
        spot = np.array([6.15, -2.4, 0])
        ring = Circle(radius=0.62, color=LINE, stroke_width=8).move_to(spot)
        sweep = Arc(radius=0.62, start_angle=PI / 2, angle=-TAU + 0.001, color=PRICE, stroke_width=9).move_arc_center_to(spot)
        mark = serif("?", 54, PRICE).move_to(spot)
        self.play(FadeIn(ring), FadeIn(mark), run_time=0.25)
        for i in range(seconds):
            self.sfx("tick", 0.6, delay=float(i))
        self.play(Create(sweep), run_time=seconds, rate_func=linear)
        self.play(FadeOut(VGroup(ring, sweep, mark)), run_time=0.2)

    def reveal(self, b, chance, price, verdict, color, marks):
        """Show the answer on the same meter used throughout the video."""
        meter = PriceMeter(9.0, 0.7, top=0.6).move_to(DOWN * 2.35 + LEFT * 1.6)
        first, second, last = marks
        line = meter.line(price)
        price_label = bold(f"price {percent(price)}", 32, PRICE)
        self.play(FadeIn(meter), run_time=0.3)
        bar = meter.bar(chance)
        chance_label = bold(f"chance {percent(chance)}", 32, CHANCE).next_to(meter.track, UP, buff=0.42).align_to(meter.track, LEFT)
        b.until(first, 0.2)
        self.play(GrowFromEdge(bar, LEFT), FadeIn(chance_label), run_time=0.6)
        b.until(second, 0.2)
        price_label.next_to(meter.track, UP, buff=0.42)
        price_label.set_x(max(line.get_x(), meter.track.get_left()[0] + 4.2))
        self.play(FadeIn(line, shift=DOWN * 0.2), FadeIn(price_label), run_time=0.5)
        b.until(last)
        word = serif(verdict, 76, color).move_to([5.3, -2.3, 0])
        self.sfx("good" if color == GOOD else "fold")
        self.play(FadeIn(word, scale=1.35), run_time=0.4)

    def setup_hand(self, hero, board, pot, bet):
        table = HandTable(hero, board, pot, bet, card=1.5)
        for m in (table.hero, table.hero_name):
            m.shift(UP * 0.05)
        VGroup(table.board, table.pot, table.bet, table.villain, table.villain_name).shift(UP * 0.35)
        return table

    def slide_up(self, table):
        """Make room for the meter."""
        self.play(FadeOut(VGroup(table.villain, table.villain_name)), FadeOut(table.hero_name),
                  VGroup(table.board, table.pot, table.bet).animate.shift(UP * 0.95),
                  table.hero.animate.scale(0.8).move_to(UP * 0.02), run_time=0.7)

    def hand_one(self):
        draw, bet = Draw(GUTSHOT, board_cards=4), Bet(80, 20)
        t = self.setup_hand("Td 9d", "7c 6s 2h Kd", 80, 20)
        with self.say("quiz1", gap=0.2) as b:
            self.play(FadeIn(t.villain), FadeIn(t.villain_name), FadeIn(t.hero_name), run_time=0.4)
            self.deal(*t.hero, start=DOWN * 6)
            b.until("one", 0.6)
            self.deal(*t.board, run_time=0.9)
            b.until("pot")
            self.sfx("chips")
            self.play(FadeIn(t.pot, shift=DOWN * 0.4), run_time=0.4)
            b.until("bet")
            self.sfx("chips")
            self.play(FadeIn(t.bet, shift=DOWN * 0.4), run_time=0.4)
        self.countdown()
        with self.say("quiz1a", gap=0.9) as b:
            self.slide_up(t)
            self.reveal(b, draw.shortcut, bet.price, "Fold", BAD, ("outs", "price", "fold"))
        self.clear_table(0.4)

    def hand_two(self):
        draw, bet = Draw(FLUSH_AND_STRAIGHT_DRAW, board_cards=3), Bet(100, 100)
        assert percent(draw.chance) == "54%"
        t = self.setup_hand("8h 7h", "9h 6h Kc", 100, 100)
        tags = VGroup(tag("flush draw", "#FF8A7A", 26), tag("straight draw", CHANCE, 26)).arrange(DOWN, buff=0.2).next_to(t.hero, RIGHT, buff=0.5)
        outs = serif("15 outs", 48, CHANCE).next_to(t.hero, LEFT, buff=0.7)
        with self.say("quiz2", gap=0.2) as b:
            self.play(FadeIn(t.villain), FadeIn(t.villain_name), run_time=0.3)
            self.deal(*t.hero, start=DOWN * 6)
            b.until("flop", 0.3)
            self.deal(*t.board, run_time=0.8)
            b.until("same", 1.6)
            self.play(LaggedStart(*[FadeIn(x, shift=LEFT * 0.2) for x in tags], lag_ratio=0.6), run_time=1.1)
            b.until("fifteen", 0.2)
            self.play(FadeIn(outs), run_time=0.4)
            b.until("pot")
            self.sfx("chips")
            self.play(FadeIn(t.pot, shift=DOWN * 0.4), run_time=0.4)
            b.until("all")
            self.sfx("chips")
            self.play(FadeIn(t.bet, shift=DOWN * 0.4), run_time=0.4)
        self.countdown()
        with self.say("quiz2a", gap=0.9) as b:
            self.play(FadeOut(tags), FadeOut(outs), run_time=0.2)
            self.slide_up(t)
            self.reveal(b, draw.chance, bet.price, "Call", GOOD, ("fiftyfour", "price", "call"))
        self.clear_table(0.4)

    def hand_three(self):
        bet = Bet(100, 100)
        t = self.setup_hand("Ac Jd", "Jh 8s 5c 2d Qs", 100, 100)
        question = serif("What do you ask?", 40, PRICE).next_to(t.hero, LEFT, buff=0.7)
        with self.say("quiz3", gap=0.2) as b:
            self.play(FadeIn(t.villain), FadeIn(t.villain_name), run_time=0.3)
            b.until("river", 0.6)
            self.deal(*t.board, run_time=1.1)
            b.until("pair", 0.4)
            self.deal(*t.hero, start=DOWN * 6)
            b.until("bet")
            self.sfx("chips")
            self.play(FadeIn(t.pot, shift=DOWN * 0.4), FadeIn(t.bet, shift=DOWN * 0.4), run_time=0.4)
            self.hold(b.left - 1.2)
            self.play(FadeIn(question), run_time=0.4)
        self.countdown()
        with self.say("quiz3a", gap=0.9) as b:
            self.play(FadeOut(question), run_time=0.2)
            self.slide_up(t)
            meter = PriceMeter(9.0, 0.7, top=0.6).move_to(DOWN * 2.35 + LEFT * 1.6)
            line = meter.line(bet.price)
            label = bold(f"price {percent(bet.price)}", 32, PRICE).next_to(meter.track, UP, buff=0.42).align_to(meter.track, LEFT)
            self.play(FadeIn(meter), FadeIn(line, shift=DOWN * 0.2), FadeIn(label), run_time=0.5)
            b.until("bluff", 0.3)
            ask = bold("how often are they bluffing?", 32, CHANCE).next_to(meter.track, UP, buff=0.42).align_to(meter.track, RIGHT)
            less, more = meter.zone(0, bet.price, BAD), meter.zone(bet.price, meter.top, GOOD)
            verdicts = VGroup(bold("less: fold", 28, BAD).move_to(less), bold("more: call", 28, GOOD).move_to(more))
            line.set_z_index(2)
            self.play(FadeIn(ask), FadeIn(less), FadeIn(more), run_time=0.6)
            self.play(FadeIn(verdicts), run_time=0.4)
            b.until("call")
            self.sfx("good")
            self.play(more.animate.set_fill(opacity=0.55), verdicts[1].animate.set_color(IVORY),
                      VGroup(less, verdicts[0]).animate.fade(0.6),
                      FadeIn(serif("Call", 76, GOOD).move_to([5.3, -2.3, 0]), scale=1.35), run_time=0.4)
        self.clear_table(0.5)


class LongRun(NarratedScene):
    def construct(self):
        self.the_same_hand()
        self.ten_thousand_hands()
        self.last_words()
        self.cheat_sheet()

    def the_same_hand(self):
        t = HandTable(HERO, TURN_BOARD, pot=100, bet=25)
        t.board.shift(LEFT * 0.68)
        slot = t.empty_slot()
        chance = bold(f"chance {percent(CHANCE_NOW)}", 36, CHANCE)
        price = bold(f"price {percent(SMALL.price)}", 36, PRICE)
        sums = VGroup(chance, price).arrange(DOWN, buff=0.25, aligned_edge=LEFT).next_to(t.hero, RIGHT, buff=0.8)
        with self.say("end1", gap=0.5) as b:
            b.until("start", 0.8)
            self.play(FadeIn(t), FadeIn(slot), run_time=0.8)
            b.until("price", 1.6)
            self.play(FadeIn(chance), run_time=0.4)
            b.until("price", 0.1)
            self.play(FadeIn(price), run_time=0.4)
            b.until("call")
            mine = chips(25, "you", 0.66).next_to(t.hero, UP, buff=0.12).shift(LEFT * 3.4 + DOWN * 0.8)
            self.sfx("chips")
            self.play(FadeIn(mine, shift=UP * 0.6), run_time=0.5)

        card = CardMob("Qc", t.board.height).move_to(slot)
        back = CardMob(None, t.board.height).move_to(slot)
        with self.say("end2", gap=0.9) as b:
            self.deal(back, start=UP * 6)
            b.until("card", 0.45)
            self.sfx("card")
            self.play(back.animate(rate_func=rate_functions.ease_in_sine).stretch(0.02, 0), run_time=0.22)
            self.remove(back, slot)
            card.stretch(0.02, 0)
            self.play(card.animate(rate_func=rate_functions.ease_out_sine).stretch(50, 0), run_time=0.25)
            self.hold(b.left - 0.9)
            self.sfx("fold")
            self.play(t.hero.animate.set_opacity(0.35), t.pot[0].animate.move_to([0, 4.6, 0]).set_opacity(0),
                      t.bet[0].animate.move_to([0, 4.6, 0]).set_opacity(0), mine.animate.move_to([0, 4.6, 0]).set_opacity(0),
                      FadeOut(VGroup(sums, t.pot[1:], t.bet[1:])), run_time=0.8)
        lost = serif("−$25", 120, BAD)
        perfect = serif("Perfectly played.", 84, GOOD).next_to(lost, DOWN, buff=0.5)
        everything = Group(*[m for m in self.mobjects if m is not self.camera.frame])
        with self.say("end3", gap=1.0) as b:
            self.play(FadeOut(everything), FadeIn(lost), run_time=0.5)
            b.until("perfect", 0.1)
            self.sfx("good")
            self.play(FadeIn(perfect, shift=UP * 0.2), run_time=0.5)
        self.clear_table(0.4)

    def ten_thousand_hands(self):
        n, people = 10_000, 24
        walks = repeated_decision(SMALL, CHANCE_NOW, n, people, seed=21)
        assert (walks[:, -1] > 0).all()
        W, H, x0, y0 = 11.6, 5.6, -5.9, -2.7
        top = 62_000
        at = lambda i, v: np.array([x0 + W * i / n, y0 + H * v / top, 0])
        pick = np.unique(np.concatenate([np.arange(0, 60), np.geomspace(60, n, 260).astype(int)]))
        # the first player starts with the $25 loss we just watched
        losers = np.flatnonzero(walks[:, 1] < 0)
        hero = losers[np.argsort(walks[losers, -1])[len(losers) // 2]]
        paths = VGroup()
        for k in range(people):
            line = VMobject(stroke_color=PRICE if k == hero else CHANCE, stroke_width=6 if k == hero else 2, stroke_opacity=1 if k == hero else 0.5)
            paths.add(line.set_points_as_corners([at(i, walks[k, i]) for i in pick]))
        ours = paths[hero]
        paths.remove(ours)
        axis = Line(at(0, 0), at(n, 0), color=MUTED, stroke_width=3)
        labels = VGroup(*[words(f"{i:,}", 24, MUTED).next_to(at(i, 0), DOWN, buff=0.2) for i in (2500, 5000, 7500, 10000)],
                        words("times you make this same call", 28, MUTED).next_to(at(n / 2, 0), DOWN, buff=0.62))
        money_ = bold("winnings", 28, MUTED).next_to(at(0, top), RIGHT, buff=0.1)
        frame = self.camera.frame
        start_w = W * 40 / n
        near = at(12, 0)
        tiny = start_w / config.frame_width  # everything drawn at this scale looks normal-sized
        first = VGroup(Dot(at(1, -25), radius=0.14 * tiny, color=BAD), bold("one hand", 36, BAD).scale(tiny))
        first[1].next_to(first[0], DOWN, buff=0.25 * tiny)
        ours.set_stroke(width=6 * tiny)
        axis.set_stroke(width=3 * tiny)
        frame.set(width=start_w).move_to(near)
        with self.say("end4", gap=1.0) as b:
            self.play(FadeIn(axis), FadeIn(ours), FadeIn(first), run_time=0.4)
            b.until("many", 0.8)
            self.sfx("whoosh", 0.6)

            def pull(m, a):
                a = rate_functions.ease_in_out_sine(a)
                w = start_w * (config.frame_width / start_w) ** a
                m.set(width=w).move_to(near * (w - config.frame_width) / (start_w - config.frame_width))
                ours.set_stroke(width=6 * w / config.frame_width)  # strokes live in scene units
                axis.set_stroke(width=3 * w / config.frame_width)
            self.play(UpdateFromAlphaFunc(frame, pull, rate_func=linear), run_time=3.0)
            self.play(FadeIn(labels), FadeIn(money_), run_time=0.4)
            b.until("climb", 1.4)
            self.play(LaggedStart(*[Create(p) for p in paths], lag_ratio=0.02), run_time=1.8)
            self.bring_to_front(ours)
        self.wait(0.5)
        self.clear_table(0.5)

    def last_words(self):
        a = serif("You can't control the cards.", 58, MUTED)
        c = serif("You can control what you pay.", 60, PRICE)
        VGroup(a, c).arrange(DOWN, buff=0.7).shift(UP * 0.4)
        with self.say("end5", gap=1.0) as b:
            self.play(FadeIn(a), run_time=0.8)
            b.until("pay", 0.9)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.8)
        self.clear_table(0.6)

    def cheat_sheet(self):
        page = cheat_sheet()
        with self.say("end6", gap=0.3) as b:
            self.play(FadeIn(page, shift=UP * 0.2), run_time=0.9)
        self.wait(9.0)
        self.clear_table(1.5)
        self.wait(0.5)


def cheat_sheet() -> VGroup:
    """Everything on one page, every figure computed by the domain."""
    title = serif("Poker on one page", 48).to_edge(UP, buff=0.25)

    def table(heading, rows, colors, widths, columns=()):
        head = VGroup(bold(heading, 27, PRICE))
        body = VGroup()
        for i, row in enumerate(rows):
            cells = VGroup()
            for text, color, x in zip(row, colors, widths):
                cell = words(text, 24, color, weight="BOLD" if x else "NORMAL")
                cell.move_to([x, -i * 0.46, 0])
                cell.align_to([x, 0, 0], LEFT if x == 0 else RIGHT)
                cell.shift(UP * (-i * 0.46 - cell[0].get_bottom()[1]))  # sit on the row's baseline
                cells.add(cell)
            body.add(cells)
        baseline = head[0][0].get_bottom()[1]
        body.align_to(head, LEFT).shift(UP * (baseline - 0.62 - body[0][0][0].get_bottom()[1]))
        for text, x in zip(columns, widths[1:]):
            label = words(text, 19, MUTED)
            head.add(label.align_to(body.get_left() + RIGHT * x, RIGHT).align_to(head[0], DOWN))
        return VGroup(head, body)

    def boxed(content, w, h, x, y):
        box = panel(w, h).move_to([x, y, 0])
        content.move_to(box).align_to(box, UP).shift(DOWN * 0.3)
        content.align_to(box, LEFT).shift(RIGHT * 0.35)
        return VGroup(box, content)

    outs = [(n, str(o), f"{percent(Draw(o, 4).shortcut)}", f"{percent(Draw(o, 3).shortcut)}") for n, o in
            (("Flush draw", FLUSH_DRAW), ("Open-ended straight", OPEN_ENDED), ("Two overcards", TWO_OVERCARDS), ("Gutshot", GUTSHOT))]
    chance = boxed(table("Your chance", outs, (IVORY, CHANCE, CHANCE, TWO_CARDS), (0, 3.6, 5.05, 6.6),
                         ("outs", "1 card ×2", "2 cards ×4")), 7.3, 2.75, -3.05, 1.6)
    prices = [(n, percent(Bet(1, s).price)) for n, s in (("¼ pot bet", 0.25), ("½ pot bet", 0.5), ("Full pot bet", 1), ("2× pot bet", 2))]
    price = boxed(table("The price = call ÷ final pot", prices, (IVORY, PRICE), (0, 4.4)), 5.6, 2.75, 3.75, 1.6)
    bluffs = [(n, percent(Bet(1, s).bluff_break_even)) for n, s in (("½ pot bluff", 0.5), ("Full pot bluff", 1), ("2× pot bluff", 2))]
    bluff = boxed(table("Folds a pure bluff needs", bluffs, (IVORY, BAD), (0, 4.4)), 5.6, 2.3, 3.75, -1.1)
    habits = [(t,) for t in ("Fold about 3 hands in 4", "Play more hands when you act last", "Bet more often than you call")]
    habit = boxed(table("Habits", habits, (IVORY,), (0,)), 7.3, 2.3, -3.05, -1.1)

    def rule(sign, color, text):
        row = VGroup(bold("chance", 30, CHANCE), bold(sign, 30, MUTED), bold("price", 30, PRICE), bold(text, 30, color))
        row.arrange(RIGHT, buff=0.25)
        for part, letter in ((row[0], 0), (row[2], 1), (row[3], 0)):  # the "p" hangs below the line
            part.shift(UP * (row[0][0].get_bottom()[1] - part[letter].get_bottom()[1]))
        return row

    rules = VGroup(rule(">", GOOD, "call or raise"), rule("<", BAD, "fold, or bluff if you can still improve")).arrange(RIGHT, buff=0.9).scale_to_fit_width(12.6)
    foot = VGroup(rules, words("Bring at most 1/20 of your poker money. Stop when you're angry.", 24, MUTED)).arrange(DOWN, buff=0.3).to_edge(DOWN, buff=0.42)
    return VGroup(title, chance, price, bluff, habit, foot)
