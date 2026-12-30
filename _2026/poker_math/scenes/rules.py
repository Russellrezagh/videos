"""What beats what, and one whole hand played out."""
import numpy as np
from manim import *

from domain.cards import cards
from domain.hands import HandCategory, best_values, category_of, five_card_counts
from domain.table import Hand
from studio.cast import Player
from studio.mobjects import *
from studio.mobjects import Table as PokerTable
from studio.scene import NarratedScene
from studio.theme import *

EXAMPLES = {
    HandCategory.HIGH_CARD: ("Kd Jc 8s 6h 2c", "nothing"),
    HandCategory.ONE_PAIR: ("9s 9d Kh 7c 3s", "a pair"),
    HandCategory.TWO_PAIR: ("Jd Jc 4h 4s Ac", "two pair"),
    HandCategory.THREE_OF_A_KIND: ("7h 7s 7d Kc 2s", "three of a kind"),
    HandCategory.STRAIGHT: ("5s 6d 7h 8c 9d", "straight"),
    HandCategory.FLUSH: ("Ah Jh 8h 6h 2h", "flush"),
    HandCategory.FULL_HOUSE: ("Qs Qh Qd 8c 8s", "full house"),
    HandCategory.FOUR_OF_A_KIND: ("5s 5h 5d 5c Kd", "four of a kind"),
    HandCategory.STRAIGHT_FLUSH: ("5s 6s 7s 8s 9s", "straight flush"),
}


def example(category: HandCategory, height: float = 0.5, width: float = 1.26) -> VGroup:
    row = VGroup(*[mini_card(c, height) for c in cards(EXAMPLES[category][0])])
    step = (width - row[0].width) / 4
    for i, c in enumerate(row):
        c.move_to([(i - 2) * step, 0, 0])
    return row


def deal_at_random(hands: int, seed: int) -> np.ndarray:
    """The category of each of `hands` honestly shuffled five-card hands."""
    rng = np.random.default_rng(seed)
    decks = np.array([rng.permutation(52)[:5] for _ in range(hands)])
    return category_of(best_values(decks))


class Cards(NarratedScene):
    def construct(self):
        self.chapter()
        self.two_and_five()
        self.best_five()
        self.sort_a_thousand()
        self.straight_or_flush()
        self.staircase()

    def two_and_five(self):
        t = PokerTable()
        with self.say("cards1", gap=0.6) as b:
            self.play(FadeIn(t), run_time=0.6)
            b.until("two", 0.6)
            backs = {w: t.cards_at(w) for w in t.players}
            self.deal(*[backs[w][i] for i in range(2) for w in ("Red", "Green", "Purple", "Blue")], start=np.array([0, 0.5, 0]), lag=0.1)
            mine = t.cards_at("Blue", "Qs 8d")
            self.play(FadeOut(backs["Blue"]), FadeIn(mine), *[p.feel("sly", (-0.3, -0.9)) for w, p in t.players.items() if w != "Blue"],
                      t.blue.feel("thinking", (1, 0)), run_time=0.5)
            b.until("five", 0.3)
            board = VGroup(*[CardMob(c, 1.12).move_to(t.board_slot(i)) for i, c in enumerate("Qh 4s 8c Kd 2h".split())])
            self.deal(*board, start=UP * 3, lag=0.3)
            b.until("shares", 0.4)
            rays = VGroup(*[Line(board.get_center() + np.array([x, y, 0]), end, color=CREAM, stroke_width=3).set_z_index(-1) for x, y, end in
                            ((-1.6, 0.6, [-3.9, 1.3, 0]), (0, 0.6, [0, 1.9, 0]), (1.6, 0.6, [3.9, 1.3, 0]), (-1.2, -0.6, [-2.2, -2.0, 0]))])
            self.play(*[ShowPassingFlash(r.copy().set_z_index(5).set_stroke(GOLD, 7), time_width=0.7) for r in rays],
                      *[p.look_at(board) for p in t.players.values()], run_time=1.0)
        self.play(FadeOut(t), *[FadeOut(backs[w]) for w in ("Red", "Green", "Purple")], run_time=0.4)
        self.seven = VGroup(*mine, *board)

    def best_five(self):
        row = VGroup(*[c.copy() for c in self.seven])
        row.generate_target()
        for i, c in enumerate(row.target):
            c.scale_to_fit_height(1.9).move_to([(i - 3) * 1.55 + (0.35 if i > 1 else -0.35), 0.2, 0])
        self.remove(*self.seven)
        braces = VGroup(note("yours", 32, BLUE), note("everyone's", 32, CREAM))
        with self.say("cards2") as b:
            self.play(MoveToTarget(row), run_time=0.8)
            for label, part in zip(braces, (row[:2], row[2:])):
                line = Line(part.get_corner(DL), part.get_corner(DR), color=label.get_color(), stroke_width=4).shift(DOWN * 0.22)
                label.next_to(line, DOWN, buff=0.18)
                self.play(Create(line), FadeIn(label), run_time=0.35)
                braces.add(line)
            b.until("best", 0.3)
            best = VGroup(row[0], row[2], row[1], row[4], row[5])
            self.sfx("tick")
            self.play(FadeOut(braces), VGroup(row[3], row[6]).animate.set_opacity(0.18), run_time=0.4)
            self.play(LaggedStart(*[c.animate(path_arc=0.5).move_to([(i - 2) * 1.6, 1.0, 0]) for i, c in enumerate(best)], lag_ratio=0.12),
                      row[3].animate.move_to([-0.8, -1.7, 0]), row[6].animate.move_to([0.8, -1.7, 0]), run_time=1.1)
        self.clear_all(0.4)

    def sort_a_thousand(self):
        order = list(EXAMPLES)
        pitch, floor = 1.5, -1.75
        x = {c: (i - 4) * pitch for i, c in enumerate(order)}
        labels = self.labels = VGroup()
        for c in order:
            pic = example(c).move_to([x[c], floor - 0.45, 0])
            name = VGroup(*[words(w, 25, DUST) for w in (EXAMPLES[c][1].replace(" of a ", " of a|").replace("straight flush", "straight|flush").split("|"))])
            labels.add(VGroup(pic, name.arrange(DOWN, buff=0.07).next_to(pic, DOWN, buff=0.16)))
        ground = Line([-6.8, floor, 0], [6.8, floor, 0], color=DUST, stroke_width=3)
        found = deal_at_random(1000, 4)
        size, per_row = 0.088, 13
        heap = {c: 0 for c in order}
        dots, ends = VGroup(), []
        rng = np.random.default_rng(1)
        for v in found:
            c = HandCategory(int(v))
            k = heap[c]
            heap[c] += 1
            ends.append([x[c] + (k % per_row - (per_row - 1) / 2) * (size + 0.012), floor + 0.07 + (k // per_row) * (size + 0.012), 0])
            dots.add(Square(size, stroke_width=0, fill_opacity=1, fill_color=interpolate_color(ManimColor(CREAM), ManimColor(GOLD), min(1, c / 5))))
        print("thousand hands:", {c.name: n for c, n in heap.items()})
        ends = np.array(ends)
        begins = np.array([[rng.uniform(-0.5, 0.5), 4.3, 0] for _ in ends])
        start = np.sort(rng.uniform(0, 0.78, len(ends)))

        def fall(group, a):
            u = np.clip((a - start) / 0.2, 0, 1)
            pos = begins + (ends - begins) * np.stack([u, u ** 2, u], axis=1)
            for d, p, visible in zip(group, pos, u > 0):
                d.move_to(p).set_fill(opacity=float(visible))

        with self.say("cards3", gap=0.5) as b:
            puzzle = example(HandCategory.HIGH_CARD, 1.6, 5.6).move_to(UP * 0.6)
            self.play(FadeIn(puzzle), run_time=0.5)
            b.until("rare", 0.3)
            title = bold("Rare beats common.", 58).move_to(UP * 0.6)
            self.play(FadeOut(puzzle), FadeIn(title, shift=UP * 0.1), run_time=0.5)
            b.until("thousand", 0.9)
            self.play(FadeOut(title), Create(ground), LaggedStart(*[FadeIn(l, shift=UP * 0.2) for l in labels], lag_ratio=0.08), run_time=1.0)
            self.sfx("shuffle", 0.8)
            self.play(UpdateFromAlphaFunc(dots, fall), rate_func=linear, run_time=max(4.2, b.left + 1.0))

        with self.say("cards4", gap=0.7) as b:
            def light(*cats):
                return [l.animate.set_opacity(1 if c in cats else 0.3) for c, l in zip(order, labels)]
            for mark, cats in (("half", order[:1]), ("pair", order[1:2]), ("twop", order[2:3]), ("trips", order[3:4])):
                b.until(mark)
                self.play(*light(*cats), run_time=0.35)
            b.until("nothing", 0.8)
            self.play(*light(*order[4:]), run_time=0.4)
            b.until("nothing", 0.1)
            magnify = Ellipse(width=7.6, height=0.55, color=GOLD, stroke_width=4).move_to([x[order[6]], floor + 0.18, 0])
            self.play(Create(magnify), run_time=0.7)
        self.play(FadeOut(VGroup(dots, ground, magnify, labels)), run_time=0.5)

    def straight_or_flush(self):
        s = card_row("5s 6d 7h 8c 9d", 1.75, 0.06).move_to([-3.6, 0.3, 0])
        f = card_row("Ah Jh 8h 6h 2h", 1.75, 0.06).move_to([3.6, 0.3, 0])
        s_name, f_name = bold("straight", 40).next_to(s, DOWN, buff=0.75), bold("flush", 40).next_to(f, DOWN, buff=0.75)
        with self.say("cards5", gap=0.2) as b:
            b.until("these", 0.5)
            self.deal(*s, *f, lag=0.06)
            b.until("straight")
            self.sfx("tick")
            self.play(LaggedStart(*[c.animate.shift(UP * (i - 2) * 0.2) for i, c in enumerate(s)], lag_ratio=0.15), FadeIn(s_name), run_time=0.9)
            b.until("flush")
            self.sfx("tick")
            self.play(LaggedStart(*[Indicate(c, 1.12, color=None) for c in f], lag_ratio=0.12), FadeIn(f_name), run_time=1.0)
            b.until("win", 0.5)
            self.pose("Which one wins?", at=UP * 3.05, size=46)
        self.think(5.0)

        counts = five_card_counts()
        assert (counts[HandCategory.STRAIGHT], counts[HandCategory.FLUSH]) == (10_200, 5_108)

        def field(n, color, at):
            size = 0.27
            return VGroup(*[Square(size * 0.82, stroke_width=0, fill_color=color, fill_opacity=1).move_to([at + (i % 17 - 8) * size, -0.35 - (i // 17) * size, 0])
                            for i in range(n)])
        with self.say("cards6", gap=0.6) as b:
            self.play(s.animate.scale(0.72).move_to([-3.6, 1.9, 0]), f.animate.scale(0.72).move_to([3.6, 1.9, 0]),
                      s_name.animate.scale(0.9).move_to([-3.6, 0.75, 0]), f_name.animate.scale(0.9).move_to([3.6, 0.75, 0]), run_time=0.7)
            key = note("each square is a hundred different hands", 27).move_to([0, -3.2, 0])
            ss, ff = field(102, CREAM, -3.6), field(51, GOLD, 3.6)
            b.until("s", 0.2)
            self.play(FadeIn(key), LaggedStart(*[FadeIn(q, scale=0.4) for q in ss], lag_ratio=0.02), run_time=1.3)
            b.until("f", 0.2)
            self.play(LaggedStart(*[FadeIn(q, scale=0.4) for q in ff], lag_ratio=0.02), run_time=1.0)
            b.until("many", 0.2)
            outline = Rectangle(width=17 * 0.27 + 0.06, height=3 * 0.27 + 0.06, color=GOLD, stroke_width=4).move_to(ff)
            ghost = outline.copy().move_to([-3.6, ff.get_y(), 0])
            self.play(Create(outline), run_time=0.4)
            self.play(TransformFromCopy(outline, ghost), run_time=0.7)
            self.play(ghost.animate.shift(DOWN * 3 * 0.27), run_time=0.45)
            self.sfx("good")
            self.play(f.animate.scale(1.15), f_name.animate.set_color(GOLD), VGroup(s, s_name).animate.set_opacity(0.35), run_time=0.5)
        self.clear_all(0.45)

    def staircase(self):
        steps = VGroup()
        for i, l in enumerate(self.labels):
            l.set_opacity(1).move_to([(i - 4) * 1.5, -2.6 + i * 0.55, 0], aligned_edge=UP)
            top = l[0].get_bottom()[1] - 0.05
            steps.add(Line([l.get_x() - 0.72, top, 0], [l.get_x() + 0.72, top, 0], color=interpolate_color(ManimColor(DUST), ManimColor(GOLD), i / 8), stroke_width=5))
        arrow = pointer([-4.6, 0.4, 0], [1.4, 2.6, 0], GOLD, -0.35)
        tip = note("harder to get", 36, GOLD).move_to([-2.6, 2.6, 0])
        with self.say("cards7", gap=0.8) as b:
            self.sfx("page", 0.6)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(l, shift=UP * 0.3), Create(s)) for l, s in zip(self.labels, steps)], lag_ratio=0.18), run_time=2.2)
            b.until("harder", 0.4)
            self.play(Create(arrow), FadeIn(tip), run_time=0.8)
        self.clear_all()


class OneHand(NarratedScene):
    """Played on `domain.table.Hand`: the chips on screen are whatever the rules say they are."""

    def construct(self):
        self.chapter()
        self.t = t = PokerTable()
        self.hand = Hand(("Red", "Green", "Purple", "Blue"))
        self.bets = {w: VGroup() for w in t.players}
        self.pot = VGroup()
        self.board = VGroup()
        self.before_the_flop()
        self.flop()
        self.turn()
        self.river()
        self.showdown()
        self.two_ways_to_win()

    # --- helpers -----------------------------------------------------------------
    def act(self, move: str, *amount, mood: str = "calm", also=()):
        """Let the rules decide what happens, then show it."""
        who = self.hand.to_act
        action = getattr(self.hand, move)(*amount)
        p = self.t.players[who]
        word = {"raise_to": "raise"}.get(move, move)
        side = {"Red": LEFT * 1.35 + DOWN * 0.1, "Green": RIGHT * 1.45 + UP * 0.2, "Purple": RIGHT * 1.3 + DOWN * 0.1, "Blue": LEFT * 1.5}[who]
        label = bold(word, 40, p.shade).move_to(p.get_center() + side)
        anims = [FadeIn(label, scale=0.8), p.feel(mood, self.t._inward(who)), *also]
        if move == "fold":
            self.sfx("fold")
            anims.append(self.held[who].animate.move_to(self.t.CENTRE + UP * 0.3).scale(0.5).set_opacity(0))
        elif move == "check":
            self.sfx("knock")
        else:
            new = self.t.bet_at(who, action.in_front)
            old = self.bets[who]
            incoming = VGroup(*new[len(old):])
            self.sfx("chips", 0.9, 0.25)
            start = p.get_center() + (self.t.CENTRE - p.get_center()) * 0.25
            anims += [*[o.animate.move_to(n) for o, n in zip(old, new)], FadeIn(incoming, target_position=start)]
            self.bets[who] = new
        self.play(*anims, run_time=0.65)
        if move != "fold" and move != "check":
            self.remove(*old), self.add(new)
        self.play(FadeOut(label, run_time=0.3, rate_func=rate_functions.ease_in_quint))

    def collect(self, extra=()):
        """End of a round: every bet slides into the pot."""
        self.hand.next_street()
        new = chips(self.hand.pot, "Pot", 0.46, per_stack=8).move_to(self.t.POT)
        loose = VGroup(*[c for b in self.bets.values() for c in b])
        self.sfx("chips", 1.0, 0.3)
        if len(loose):
            self.play(LaggedStart(*[c.animate.move_to(new.get_center()) for c in loose], lag_ratio=0.02), run_time=0.6)
            self.play(FadeOut(loose), FadeOut(self.pot), FadeIn(new), run_time=0.25)
            self.pot = new
        self.bets = {w: VGroup() for w in self.t.players}

    def turn_over(self, *names):
        new = [CardMob(c, 1.12).move_to(self.t.board_slot(len(self.board) + i)) for i, c in enumerate(names)]
        self.deal(*new, start=UP * 3, lag=0.18)
        self.board.add(*new)

    def street_name(self, text: str, *slots: int):
        """Name the cards that just arrived, underneath them."""
        middle = np.mean([self.t.board_slot(i)[0] for i in slots])
        label = italic(text, 44, GOLD).move_to([middle, -0.98, 0])
        self.play(FadeIn(label, shift=UP * 0.1), run_time=0.35)
        return label

    # --- the hand ------------------------------------------------------------------
    def before_the_flop(self):
        t = self.t
        with self.say("play1") as b:
            self.play(FadeIn(t), run_time=0.6)
            b.until("cards", 0.7)
            self.held = {w: t.cards_at(w) for w in t.players}
            self.deal(*[self.held[w][i] for i in range(2) for w in ("Red", "Green", "Purple", "Blue")], start=np.array([0, 0.5, 0]), lag=0.07)
            mine = t.cards_at("Blue", "6h 5h")
            self.play(FadeOut(self.held["Blue"]), FadeIn(mine), t.blue.feel("calm", (1, 0)), run_time=0.45)
            self.held["Blue"] = mine
            b.until("blinds", 0.3)
            for w in ("Red", "Green"):
                self.bets[w] = t.bet_at(w, self.hand.in_front[w])
                self.sfx("chips", 0.8, 0.15)
                self.play(FadeIn(self.bets[w], target_position=t.players[w].get_center()), run_time=0.45)
        with self.say("play2") as b:
            b.until("first", 0.4)
            self.play(t.purple.feel("sad", (-0.4, -1)), run_time=0.4)
            b.until("folds", 0.1)
            self.act("fold", mood="bored")
            b.until("nothing", 0.2)
            self.play(t.purple.animate.fade(0.7), run_time=0.4)
        with self.say("play3") as b:
            self.play(t.blue.feel("thinking"), run_time=0.4)
            b.until("call", 0.15)
            self.act("call")
        with self.say("play4") as b:
            self.play(t.red.feel("sly"), run_time=0.4)
            b.until("raises", 0.1)
            self.act("raise_to", 40, mood="sly")
            b.until("green", 0.2)
            self.act("fold", mood="sad")
            self.play(t.green.animate.fade(0.7), run_time=0.3)
            b.until("callb", 0.1)
            self.act("call")

    def flop(self):
        t = self.t
        with self.say("play5") as b:
            b.until("same", 0.2)
            self.play(*[Indicate(self.bets[w], 1.2, color=None) for w in ("Red", "Blue")], run_time=0.7)
            b.until("middle", 0.5)
            self.collect()
            pot = note("the pot", 32, GOLD).next_to(self.pot, UP, buff=0.15)
            self.play(FadeIn(pot), run_time=0.25)
            self.turn_over("Kh", "9h", "2c")
            b.until("flop", 0.1)
            label = self.street_name("the flop", 0, 1, 2)
        with self.say("play6", gap=0.2) as b:
            self.play(FadeOut(label), FadeOut(pot), t.blue.feel("thinking"), run_time=0.4)
            b.until("hoping", 0.3)
            self.pose("What are you", "hoping for?", at=[4.5, -2.75, 0], size=38)
        self.think(6.0, Succession(Wait(2), t.blue.blink(), Wait(1.4), t.blue.look_at(self.board), Wait(0.5)))
        hearts = [self.held["Blue"][0], self.held["Blue"][1], self.board[0], self.board[1]]
        glow = lambda m: SurroundingRectangle(m, color=GOLD, buff=0.03, corner_radius=0.1, stroke_width=6)
        marks = VGroup(*[glow(h) for h in hearts])
        slot = DashedVMobject(RoundedRectangle(width=0.8, height=1.12, corner_radius=0.08, color=GOLD, stroke_width=4), num_dashes=22).move_to(t.board_slot(3))
        dream = suit_shape(cards("Ah")[0].suit, 0.5).move_to(slot).set_opacity(0.55)
        with self.say("play7") as b:
            b.until("hearts")
            self.play(LaggedStart(*[Create(m) for m in marks], lag_ratio=0.35), run_time=1.3)
            self.play(Create(slot), FadeIn(dream, scale=0.6), t.blue.feel("happy", (0.6, 0.8)), run_time=0.7)
            b.until("nothing", 0.3)
            self.play(FadeOut(marks), FadeOut(slot), FadeOut(dream), t.blue.feel("worried", (0.6, 0.6)), run_time=0.5)

    def turn(self):
        t = self.t
        with self.say("play8") as b:
            b.until("checks", 0.1)
            self.act("check")
            b.until("too", 0.3)
            self.act("check")
            self.hand.next_street()
            self.turn_over("Js")
            b.until("turn", 0.1)
            label = self.street_name("the turn", 3)
        with self.say("play9", gap=0.7) as b:
            b.until("help", 0.1)
            self.play(t.blue.feel("sad"), FadeOut(label), run_time=0.4)
            b.until("bets", 0.1)
            self.act("bet", 25, mood="sly")
            self.play(t.blue.feel("thinking"), run_time=0.3)
            b.until("call", 0.1)
            self.act("call")
            b.until("moment", 0.1)
            flash = Rectangle(width=15, height=9, stroke_width=0, fill_color=WHITE, fill_opacity=0.75).set_z_index(30)
            frame = Rectangle(width=12.9, height=7.3, stroke_color=PAPER, stroke_width=26).set_z_index(29)
            self.sfx("shutter")
            self.add(frame, flash)
            self.play(FadeOut(flash), run_time=0.5)
            self.hold(1.1)
            self.play(FadeOut(frame), run_time=0.4)

    def river(self):
        t = self.t
        with self.say("play10") as b:
            self.collect()
            b.until("river", 0.6)
            self.turn_over("3h")
            label = self.street_name("the river", 4)
            b.until("heart", 0.1)
            self.play(t.blue.feel("shocked", (0.6, 0.8)), FadeOut(label), run_time=0.4)
            self.act("check")
            b.until("bet", 0.1)
            self.act("bet", 50, mood="happy")
            self.act("call", mood="thinking")
            assert self.hand.pot == 250

    def showdown(self):
        t = self.t
        shown = card_row("Kc Qd", 1.12, 0.07).move_to([-3.35, 0.95, 0]).shift(LEFT * 0.1)
        with self.say("play11", gap=0.2) as b:
            b.until("over", 0.2)
            self.sfx("card")
            self.play(FadeOut(self.held["Red"]), FadeIn(shown), run_time=0.45)
            self.held["Red"] = shown
            b.until("wins", 0.5)
            self.pose("Who wins?", at=[4.3, -3.0, 0], size=44)
        self.think(6.0, Succession(Wait(1.5), t.red.blink(), Wait(1.2), t.blue.blink()))
        k, nine, two, jack, three = self.board
        table = VGroup(t, self.pot, *self.bets.values(), self.held["Red"], self.held["Blue"], self.board)
        veil = Rectangle(width=15, height=9, stroke_width=0, fill_color=BLACK, fill_opacity=0.93).set_z_index(10)
        rows = {
            "Red": ([self.held["Red"][0], k, self.held["Red"][1], jack, nine], 1.5),
            "Blue": ([k, nine, self.held["Blue"][0], self.held["Blue"][1], three], -1.5),
        }
        with self.say("play12", gap=0.7) as b:
            self.play(FadeIn(veil), run_time=0.4)
            made = {}
            for who, mark in (("Red", "pair"), ("Blue", "hearts")):
                b.until(mark, 0.75 if who == "Red" else 0.9)
                source, y = rows[who]
                row = VGroup(*[c.copy().set_z_index(12) for c in source])
                face = Player(who, "calm", 1.6, (1, 0)).move_to([-5.2, y, 0]).set_z_index(12)
                self.play(FadeIn(face), LaggedStart(*[c.animate.scale_to_fit_height(1.9).move_to([(i - 1.75) * 1.5, y, 0]) for i, c in enumerate(row)], lag_ratio=0.06), run_time=0.7)
                made[who] = (face, row)
                win = row[:2] if who == "Red" else row
                box = SurroundingRectangle(win, color=t.players[who].shade, buff=0.1, corner_radius=0.12, stroke_width=6).set_z_index(13)
                self.play(Create(box), run_time=0.35)
                made[who] += (box,)
            b.until("yours", 0.5)
            self.sfx("good")
            red_side = VGroup(*made["Red"])
            self.play(red_side.animate.fade(0.75), made["Blue"][0].feel("happy"), run_time=0.4)
            self.remove(red_side)
            self.play(FadeOut(VGroup(veil, *made["Blue"])), run_time=0.4)
            loot = VGroup(self.pot, *self.bets.values())
            self.sfx("chips", 1.0, 0.3)
            self.play(LaggedStart(*[c.animate.move_to([-1.3 + 0.28 * (i % 3), -1.9 + 0.05 * (i // 3), 0]) for i, c in enumerate(
                [c for g in loot for c in g])], lag_ratio=0.01), t.blue.feel("happy"), t.red.feel("sad"), run_time=0.9)
        self.clear_all(0.5)

    def two_ways_to_win(self):
        x = [-4.8, -1.6, 1.6, 4.8]
        stops = VGroup(card_row("6h 5h", 1.1), card_row("Kh 9h 2c", 1.1, 0.06), card_row("Js", 1.1), card_row("3h", 1.1))
        names = VGroup(*[note(n, 32, CREAM) for n in ("your two", "the flop", "the turn", "the river")])
        line = Arrow([-6.4, 0.55, 0], [6.6, 0.55, 0], color=DUST, stroke_width=4, buff=0, tip_length=0.22)
        coins = VGroup(*[chips(15, "Pot", 0.55, 3) for _ in x])
        for s, n, c, at in zip(stops, names, coins, x):
            s.move_to([at, 1.9, 0]), n.move_to([at, 3.0, 0]), c.move_to([at, 0.55, 0])
        with self.say("play13", gap=0.9) as b:
            self.play(Create(line), LaggedStart(*[AnimationGroup(FadeIn(s, shift=DOWN * 0.2), FadeIn(n)) for s, n in zip(stops, names)], lag_ratio=0.3), run_time=1.3)
            b.until("four", 0.1)
            for c in coins:
                self.sfx("chips", 0.6)
                self.play(FadeIn(c, shift=DOWN * 0.3), run_time=0.28)
            b.until("end", 1.6)
            crown = VGroup(Player("Blue", "happy", 1.3), card_row("6h 5h", 0.9), Player("Red", "sad", 1.3), card_row("Kc Qd", 0.9)).arrange(RIGHT, buff=0.2).move_to([-3.6, -1.6, 0])
            t1 = words("best cards at the end", 34).next_to(crown, DOWN, buff=0.35)
            self.play(FadeIn(crown, shift=UP * 0.2), FadeIn(t1), run_time=0.6)
            b.until("left", 1.0)
            crowd = VGroup(*[Player(w, m, 1.3) for w, m in (("Red", "sad"), ("Green", "sad"), ("Purple", "bored"), ("Blue", "sly"))]).arrange(RIGHT, buff=0.18).move_to([3.6, -1.6, 0])
            t2 = words("last one left", 34).next_to(crowd, DOWN, buff=0.35)
            self.play(FadeIn(crowd, shift=UP * 0.2), FadeIn(t2), run_time=0.5)
            self.play(LaggedStart(*[p.animate.fade(0.8).shift(DOWN * 0.12) for p in crowd[:3]], lag_ratio=0.3), run_time=0.9)
        self.clear_all()
