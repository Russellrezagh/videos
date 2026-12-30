"""Everything in the film on one page, as a picture to keep."""
from manim import *

from domain.chances import FLUSH_DRAW, GUTSHOT, OPEN_ENDED, Draw
from domain.pricing import Bet
from scenes.rules import EXAMPLES, example
from studio.mobjects import *
from studio.pictures import pie
from studio.theme import *

config.background_color = BLACK


def heading(text: str, x: float, y: float) -> VMobject:
    return bold(text, 23, GOLD).move_to([x, y, 0], aligned_edge=LEFT)


def line(text: str, size: float, color: str, x: float, y: float, make=words) -> VMobject:
    """Text sitting on a baseline at y, so words with and without tails line up."""
    tail = make("g", size).height - make("x", size).height
    return make(text, size, color).move_to([x, y - 0.09 - (tail if set(text) & set("gjpqy") else 0), 0], aligned_edge=DL)


class CheatSheet(Scene):
    def construct(self):
        self.add(bold("Poker on one page", 40).move_to([-6.8, 3.6, 0], aligned_edge=LEFT))
        self.add(*[Line([x, 3.0, 0], [x, -3.75, 0], color=FAINT, stroke_width=2) for x in (-2.75, 2.2)])
        self.what_beats_what(-6.8)
        self.decide(-2.4)
        self.play_it(2.55)

    def what_beats_what(self, x: float):
        self.add(heading("What beats what", x, 2.85), note("rarest first", 16).move_to([x + 2.85, 2.83, 0], aligned_edge=LEFT))
        for i, category in enumerate(reversed(EXAMPLES)):
            y = 2.25 - i * 0.69
            self.add(example(category, 0.56, 1.75).move_to([x, y, 0], aligned_edge=LEFT), line(EXAMPLES[category][1], 22, CREAM, x + 1.95, y))

    def decide(self, x: float):
        self.add(heading("How often will I win?", x, 2.85),
                 note("count the cards that save you. Then:", 17).move_to([x, 2.5, 0], aligned_edge=LEFT),
                 note("one card to come, double it. Two, times four.", 15.5).move_to([x, 2.25, 0], aligned_edge=LEFT))
        for i, (outs, name) in enumerate(((FLUSH_DRAW, "four of a suit"), (OPEN_ENDED, "four in a row"), (GUTSHOT, "a gap in the middle"))):
            y = 1.75 - i * 0.68
            chance = Draw(outs, 4).chance
            self.add(pie(chance, 0.28).move_to([x, y, 0], aligned_edge=LEFT), words(name, 21).move_to([x + 0.75, y + 0.12, 0], aligned_edge=LEFT),
                     note(f"{outs} outs: 1 in {round(1 / chance)} per card", 18, BLUE).move_to([x + 0.75, y - 0.17, 0], aligned_edge=LEFT))
        self.add(heading("What am I paying?", x, -0.35), note("your share of the final pot", 18).move_to([x, -0.72, 0], aligned_edge=LEFT))
        for i, (amount, name) in enumerate(((100, "they bet the pot"), (50, "they bet half"), (25, "they bet a quarter"))):
            y, unit = -1.22 - i * 0.62, 0.86 * amount / 100
            bet = Bet(100, amount)
            row = VGroup(*[Rectangle(width=unit, height=0.36, stroke_color=BLACK, stroke_width=2, fill_color=c, fill_opacity=1)
                           for c in [GOLD] * (100 // amount) + [RED, BLUE]]).arrange(RIGHT, buff=0).move_to([x, y, 0], aligned_edge=LEFT)
            self.add(row, words(f"1 in {round(1 / bet.price)}", 22, BLUE).move_to([x + 2.75, y, 0], aligned_edge=LEFT), note(name, 15).next_to(row, DOWN, buff=0.03, aligned_edge=LEFT))
        self.add(words("Win more often than you pay? Call.", 19, GREEN).move_to([x, -3.3, 0], aligned_edge=LEFT),
                 words("If not, fold.", 19, RED).move_to([x, -3.62, 0], aligned_edge=LEFT))

    def play_it(self, x: float):
        self.add(heading("How a hand goes", x, 2.85))
        for i, (row, name) in enumerate((("6h 5h", "your two"), ("Kh 9h 2c", "flop"), ("Js", "turn"), ("3h", "river"))):
            at = x + (0, 1.1, 2.62, 3.4)[i]
            r = card_row(row, 0.58, 0.04).move_to([at, 2.25, 0], aligned_edge=LEFT)
            self.add(r, note(name, 17).next_to(r, DOWN, buff=0.08))
        self.add(note("bet after each one. Best five of seven wins.", 16).move_to([x, 1.45, 0], aligned_edge=LEFT))
        for i, (word, meaning) in enumerate((("fold", "give up this hand"), ("check", "pass, if no one has bet"), ("call", "match their bet"), ("bet", "put in the first chips"), ("raise", "make it more expensive"))):
            y = 0.98 - i * 0.34
            self.add(line(word, 21, BLUE, x, y, bold), line(meaning, 20, CREAM, x + 0.95, y))
        self.add(heading("What could they have?", x, -1.0),
                 *[words(t, 17.5).move_to([x, -1.38 - i * 0.31, 0], aligned_edge=LEFT) for i, t in enumerate(("Start with every hand. Each bet rules", "some out. Count what's left."))])
        self.add(heading("Four habits", x, -2.2))
        for i, t in enumerate(("play fewer hands: about 1 in 4", "act last when you can", "bet more than you call", "never bet too much at once")):
            y = -2.6 - i * 0.34
            self.add(line(str(i + 1), 21, GOLD, x, y, bold), line(t, 20, CREAM, x + 0.35, y))
