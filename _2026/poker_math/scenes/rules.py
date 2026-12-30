"""How the game works, and why the hand ranking is a probability table."""
from manim import *

from domain.cards import Suit
from domain.hands import HandCategory, ROYAL_FLUSH_COUNT, TOTAL_FIVE_CARD_HANDS, five_card_counts
from studio.mobjects import *
from studio.scene import NarratedScene
from studio.theme import *

EXAMPLES = [
    ("Royal flush", "As Ks Qs Js Ts"), ("Straight flush", "9h 8h 7h 6h 5h"), ("Four of a kind", "Qs Qh Qd Qc 4s"),
    ("Full house", "Jh Js Jc 8d 8c"), ("Flush", "Ad Jd 8d 6d 3d"), ("Straight", "Tc 9d 8s 7h 6c"),
    ("Three of a kind", "7s 7h 7d Kc 2s"), ("Two pair", "Kd Ks 5h 5c 9s"), ("One pair", "Ah Ac Td 6s 3c"),
    ("High card", "Ks Jd 8c 6h 2s"),
]


def rarities() -> list[tuple[str, int]]:
    """Rarest first; the royal flush is split out of the straight flushes."""
    counts = five_card_counts()
    table = {"Royal flush": ROYAL_FLUSH_COUNT}
    for category in sorted(HandCategory, reverse=True):
        n = counts[category]
        table[category.label] = n - ROYAL_FLUSH_COUNT if category is HandCategory.STRAIGHT_FLUSH else n
    rows = [(name, table[name]) for name, _ in EXAMPLES]
    assert [n for _, n in rows] == sorted(n for _, n in rows)  # the claim the chapter makes
    return rows


def one_in(count: int) -> str:
    n = TOTAL_FIVE_CARD_HANDS / count
    return f"1 in {n:.2g}" if n < 10 else f"1 in {n:,.0f}"


class Rules(NarratedScene):
    def construct(self):
        self.open_chapter("THE BASICS", Suit.CLUBS)
        self.one_hand()
        self.two_ways()
        self.rarity()

    def one_hand(self):
        board = card_row("Jd 9h 4s Kc 2h", 1.85, 0.2).shift(UP * 1.1)
        hole = card_row("Qs Ts", 2.1, 0.2).shift(DOWN * 2.0)
        names = VGroup(
            bold("THE FLOP", 26, PRICE).next_to(board[:3], UP, buff=0.3),
            bold("TURN", 26, PRICE).next_to(board[3], UP, buff=0.3),
            bold("RIVER", 26, PRICE).next_to(board[4], UP, buff=0.3),
        )
        yours = words("only you see these", 26, MUTED).next_to(hole, RIGHT, buff=0.5)
        shared = words("everyone shares these", 26, MUTED).next_to(board, DOWN, buff=0.25)
        name = serif("Texas hold'em", 84)
        with self.say("rules1") as b:
            self.hold(0.5)
            self.play(FadeIn(name, scale=0.95), run_time=0.7)
            b.until("hole", 0.45)
            self.play(FadeOut(name), run_time=0.35)
            self.deal(*hole, start=DOWN * 6)
            self.play(FadeIn(yours), run_time=0.4)
            b.until("flop", 0.3)
            self.deal(*board[:3], run_time=0.8)
            self.play(FadeIn(names[0]), FadeIn(shared), run_time=0.35)
            b.until("turn", 0.3)
            self.deal(board[3])
            self.play(FadeIn(names[1]), run_time=0.3)
            b.until("river", 0.3)
            self.deal(board[4])
            self.play(FadeIn(names[2]), run_time=0.3)

        best = VGroup(board[3], hole[0], board[0], hole[1], board[1])
        spare = VGroup(board[2], board[4])
        label = serif("a straight: K Q J 10 9", 44).shift(DOWN * 2.6)
        stages = VGroup(*[tag(t, IVORY, 26) for t in ("TWO CARDS", "FLOP", "TURN", "RIVER")]).arrange(RIGHT, buff=1.25)
        stages.move_to(DOWN * 0.4)
        stacks = VGroup(*[chips(25, "you", 0.6).next_to(s, RIGHT, buff=0.32).align_to(s, DOWN) for s in stages])
        bets = words("bet after every step", 28, MUTED).next_to(stages, DOWN, buff=0.6)
        with self.say("rules2") as b:
            b.until("best", 0.5)
            target = best.copy()
            for card in target:
                card.scale_to_fit_height(2.1)
            target.arrange(RIGHT, buff=0.2).shift(UP * 0.4)
            self.play(FadeOut(VGroup(names, yours, shared, spare)),
                      *[m.animate.scale_to_fit_height(2.1).move_to(t) for m, t in zip(best, target)], run_time=0.9)
            self.play(FadeIn(label, shift=UP * 0.2), run_time=0.4)
            b.until("bet", 0.5)
            self.play(FadeOut(label), best.animate.scale(0.75).shift(UP * 1.6), FadeIn(stages), run_time=0.6)
            for s in stacks:
                self.sfx("chips", 0.6)
                self.play(FadeIn(s, shift=DOWN * 0.4), run_time=0.32)
            self.play(FadeIn(bets), run_time=0.3)
        self.clear_table(0.4)

    def two_ways(self):
        boxes = VGroup(panel(6, 5.2), panel(6, 5.2)).arrange(RIGHT, buff=0.5)
        nums = VGroup(*[serif(n, 60, PRICE).move_to(box.get_corner(UL) + np.array([0.6, -0.6, 0])) for n, box in zip("12", boxes)])
        a = card_row("As Ah", 2.0).move_to(boxes[0]).shift(UP * 0.4)
        c = card_row("?? ??", 2.0).move_to(boxes[1]).shift(UP * 0.4)
        ta = bold("have the best hand", 34).move_to(boxes[0]).shift(DOWN * 1.75)
        tb = bold("everyone else folds", 34).move_to(boxes[1]).shift(DOWN * 1.75)
        with self.say("rules3") as b:
            self.play(FadeIn(boxes), FadeIn(nums), run_time=0.5)
            b.until("show")
            self.deal(*a)
            self.play(FadeIn(ta), run_time=0.3)
            b.until("fold", 0.3)
            self.play(FadeIn(c), FadeIn(tb), run_time=0.4)
            self.sfx("fold")
            self.play(c[0].animate.shift(LEFT * 0.7 + UP * 0.15).rotate(0.5).set_opacity(0.3),
                      c[1].animate.shift(RIGHT * 0.7 + UP * 0.1).rotate(-0.6).set_opacity(0.3), run_time=0.7)
            self.play(boxes[1].animate.set_stroke(PRICE, 5), boxes[0].animate.set_stroke(opacity=0.4),
                      Group(a, ta, nums[0]).animate.set_opacity(0.35), run_time=0.7)
        self.clear_table(0.4)

    def rarity(self):
        rows = rarities()
        ladder = VGroup()
        for (name, example), (_, count) in zip(EXAMPLES, rows):
            cards_ = VGroup(*[mini_card(c.card, 0.5) for c in card_row(example, 1)]).arrange(RIGHT, buff=0.06)
            title, odds = bold(name, 28), words(one_in(count), 28, PRICE)
            title.move_to(LEFT * 3.4, aligned_edge=LEFT)
            cards_.move_to(RIGHT * 0.7)
            odds.move_to(RIGHT * 3.0, aligned_edge=LEFT)
            ladder.add(VGroup(title, cards_, odds))
        ladder.arrange(DOWN, buff=0.2)
        for row in ladder:  # arrange() centres rows; restore columns
            row[0].align_to(LEFT * 4.6, LEFT)
            row[1].set_x(0.3)
            row[2].align_to(RIGHT * 2.7, LEFT)
        ladder.move_to(ORIGIN)
        left = VGroup(*[r[:2] for r in ladder])
        odds = VGroup(*[r[2] for r in ladder])
        with self.say("rank1") as b:
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in left], lag_ratio=0.1), run_time=2.4)
            b.until("list")
            self.play(LaggedStart(*[Indicate(r[0], 1.06, color=PRICE) for r in left], lag_ratio=0.1), run_time=1.6)
            b.until("rare", 0.3)
            self.play(LaggedStart(*[FadeIn(o, shift=LEFT * 0.2) for o in odds[::-1]], lag_ratio=0.08), run_time=1.2)
        self.play(FadeOut(ladder), run_time=0.4)

        slabs, boxes = self.nested_map(rows[::-1])
        caption_ = words("every possible five-card hand", 30, MUTED).next_to(slabs, UP, buff=0.18)
        frame = self.camera.frame
        with self.say("rank2") as b:
            self.play(FadeIn(slabs), FadeIn(caption_), run_time=0.8)
            b.until("pair")
            self.play(boxes["One pair"].animate(rate_func=there_and_back).set_fill(PRICE, 0.95), run_time=1.3)
            self.dive(boxes["Flush"], 2.6, b.left_until("flush", 1.0, 3.0))
            self.play(boxes["Flush"].animate(rate_func=there_and_back).set_fill(PRICE, 1), run_time=1.0)
            b.until("royal", 0.5)
            self.sfx("whoosh", 0.5)
            self.dive(boxes["Royal flush"], 3.4, 2.6)
            self.play(boxes["Royal flush"].animate.set_fill(PRICE, 1), slabs[-1][1].animate.set_color(NIGHT), run_time=0.5)
        with self.say("rank3", gap=0.8) as b:
            self.sfx("whoosh", 0.4)
            self.dive(None, 1, max(1.2, b.left_until("prob", 1.2) - 0.5))
            self.play(FadeOut(slabs), FadeOut(caption_), FadeIn(ladder), run_time=0.6)
            self.play(LaggedStart(*[Indicate(o, 1.15, color=None) for o in odds[::-1]], lag_ratio=0.12), run_time=1.6)
        self.clear_table(0.5)

    def dive(self, box, margin, run_time):
        """Exponential zoom, so every second feels equally fast."""
        frame = self.camera.frame
        w0, c0 = frame.width, frame.get_center()
        w1 = config.frame_width if box is None else max(box.width, box.height * 16 / 9) * margin
        c1 = ORIGIN if box is None else box.get_center()

        def move(m, a):
            a = rate_functions.ease_in_out_sine(a)
            w = w0 * (w1 / w0) ** a
            m.set(width=w).move_to(c1 + (c0 - c1) * (w - w1) / (w0 - w1))
        self.play(UpdateFromAlphaFunc(frame, move, rate_func=linear), run_time=run_time)

    @staticmethod
    def nested_map(rows):
        """Area = share of all hands. Each slab leaves the rest for the next corner."""
        W, H = 11.6, 6.5
        x, y, w, h = -W / 2, H / 2 - 0.3, W, H
        left = TOTAL_FIVE_CARD_HANDS
        shades = ["#1E4A3B", "#24594A", "#2B6A5B", "#2C6E7A", "#3B7FA0", "#5D7FC0", "#8A74C4", "#B66BB0", "#D66A86", "#E8743F"]
        slabs, boxes = VGroup(), {}
        for i, (name, count) in enumerate(rows):
            share = count / left
            vertical = w * 1.0 >= h
            sw, sh = (w * share, h) if vertical else (w, h * share)
            gap = 0.015 * min(sw, sh)
            box = Rectangle(width=sw - gap, height=sh - gap, stroke_width=0, fill_color=shades[i], fill_opacity=1)
            box.move_to([x + sw / 2, y - sh / 2, 0])
            label = VGroup(bold(name, 40), words(one_in(count), 34, IVORY)).arrange(DOWN, buff=0.12)
            label.scale(min(sw * 0.74 / label.width, sh * 0.5 / label.height, 1.0 if i < 2 else 99)).move_to(box)
            slabs.add(VGroup(box, label))
            boxes[name] = box
            x, y, w, h = (x + sw, y, w - sw, h) if vertical else (x, y - sh, w, h - sh)
            left -= count
        return slabs, boxes
