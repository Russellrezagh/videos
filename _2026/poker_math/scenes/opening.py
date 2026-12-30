"""Why the best cards can lose, what kind of game this is, and what everyone is fighting over."""
from manim import *

from domain.cards import cards
from domain.table import Hand
from studio.cast import Player
from studio.mobjects import *
from studio.mobjects import Table as PokerTable
from studio.scene import TITLES, NarratedScene
from studio.theme import *

ACES, SEVEN_TWO = "As Ac", "7s 2d"


class Hook(NarratedScene):
    def construct(self):
        blue = Player("Blue", height=2.3, look=(1, -0.3)).move_to([-4.3, 1.1, 0])
        red = Player("Red", height=2.3, look=(-1, -0.3)).move_to([4.3, 1.1, 0])
        hers, his = card_row(SEVEN_TWO, 1.7).move_to([-4.3, -1.55, 0]), card_row(ACES, 1.7).move_to([4.3, -1.55, 0])
        self.wait(0.3)
        with self.say("hook1") as b:
            self.play(FadeIn(blue, shift=RIGHT * 0.6), FadeIn(red, shift=LEFT * 0.6), run_time=0.7)
            b.until("red")
            self.deal(*his, start=UP * 3)
            self.play(red.feel("happy"), run_time=0.4)
            b.until("blue")
            self.deal(*hers, start=UP * 3)
            b.until("worst")
            self.play(blue.feel("sad"), run_time=0.4)

        mine = chips(50, "Blue", 0.6).move_to([-2.0, -1.9, 0])
        theirs = chips(50, "Red", 0.6).move_to([2.0, -1.9, 0])
        with self.say("hook2") as b:
            self.play(blue.feel("calm", (1, -0.4)), red.feel("calm", (-1, -0.4)), FadeIn(mine), FadeIn(theirs), run_time=0.4)
            b.until("money")
            self.sfx("chips", 0.9, 0.3)
            self.play(mine.animate.move_to([-0.65, -1.2, 0]), theirs.animate.move_to([0.65, -1.2, 0]), run_time=0.7)
            pot = VGroup(mine, theirs)
            b.until("wins")
            self.sfx("chips", 1.0, 0.3)
            self.play(pot.animate.move_to([-1.55, -1.75, 0]), blue.feel("happy"), red.feel("shocked"), run_time=0.8)

        with self.say("hook3", gap=0.2) as b:
            b.until("cheat")
            self.play(blue.feel("calm", (0, 0)), run_time=0.3)
            b.until("win", 0.5)
            self.pose("How did Blue win?", at=UP * 3.0, size=46)
        pause = note("(pause the video if you want longer)", 26).next_to(self.slip, DOWN, buff=0.25)
        self.think(6.0, Succession(FadeIn(pause, run_time=0.5), Wait(4.7), FadeOut(pause, run_time=0.5)), Succession(Wait(1.2), blue.blink(), Wait(0.9), red.blink()))

        with self.say("hook4") as b:
            self.play(pot.animate.move_to([0, -1.2, 0]), blue.feel("sly", (1, -0.2)), red.feel("calm", (-1, -0.5)), run_time=0.5)
            shove = chips(200, "Blue", 0.6, per_stack=10).move_to([-1.6, 0.35, 0])
            self.play(FadeIn(shove, shift=RIGHT * 0.5), run_time=0.4)
            self.sfx("chips", 1.0, 0.3)
            self.play(shove.animate.move_to([0, 0.35, 0]), run_time=0.6)
            b.until("scared")
            self.play(red.feel("worried", (-1, -0.3)), run_time=0.35)
            backs = card_row("?? ??", 1.7).move_to(his)
            self.sfx("fold")
            self.play(FadeOut(his, run_time=0.3), FadeIn(backs, run_time=0.3))
            self.play(backs.animate.shift(DOWN * 4 + LEFT * 1.5).rotate(-0.5), red.feel("sad"), run_time=0.7)
            b.until("whatever", 0.4)
            self.play(VGroup(pot, shove).animate.move_to([-1.6, -0.75, 0]), blue.feel("happy"),
                      hers.animate(rate_func=there_and_back).shift(UP * 0.25), run_time=0.9)

        title = bold(TITLES["Hook"], 82).move_to(UP * 0.3)
        with self.say("hook5", gap=1.6) as b:
            b.until("played", 0.4)
            self.play(FadeOut(VGroup(pot, shove)), run_time=0.4)
            b.until("find", 1.9)
            self.play(FadeOut(hers, shift=DOWN), blue.animate.scale(0.75).move_to([-3.4, -2.3, 0]),
                      red.animate.scale(0.75).move_to([3.4, -2.3, 0]), run_time=0.8)
            b.until("find", 0.3)
            self.sfx("page")
            self.play(Write(title), blue.feel("calm", (0.5, 1)), red.feel("calm", (-0.5, 1)), run_time=1.4)
            b.until("ask")
            slip = QuestionSlip("?", size=54).move_to([0, -2.1, 0])
            self.sfx("paper")
            self.play(FadeIn(slip, shift=UP), blue.feel("thinking"), red.feel("thinking"), run_time=0.5)
        self.clear_all(0.7)


def chess_board(size: float = 0.52) -> VGroup:
    squares = VGroup(*[Square(size, stroke_width=0, fill_color="#8F8570" if (r + c) % 2 else "#D8CCB1", fill_opacity=1)
                       .move_to([(c - 3.5) * size, (r - 3.5) * size, 0]) for r in range(8) for c in range(8)])
    pieces = VGroup()
    for glyph, color, spots in (("♟", BLUE, ((0, 1), (1, 1), (2, 2), (5, 1), (6, 1), (7, 2))), ("♞", BLUE, ((2, 0),)), ("♜", BLUE, ((4, 0),)),
                                ("♚", BLUE, ((6, 0),)), ("♛", BLUE, ((3, 3),)), ("♟", RED, ((0, 6), (1, 5), (4, 6), (5, 6), (7, 6))),
                                ("♚", RED, ((6, 7),)), ("♜", RED, ((3, 7),)), ("♝", RED, ((4, 4),)), ("♛", RED, ((1, 7),))):
        for c, r in spots:
            shade = {BLUE: "#2B7F99", RED: "#B5352D"}[color]
            pieces.add(words(glyph, 40, shade, font="DejaVu Sans").scale_to_fit_height(size * 0.72).move_to([(c - 3.5) * size, (r - 3.5) * size, 0]))
    return VGroup(squares, pieces)


def roulette(radius: float = 1.9) -> VGroup:
    n = 37
    wheel = VGroup(Circle(radius=radius + 0.16, stroke_color="#6B5A45", stroke_width=10, fill_color=SHADE, fill_opacity=1))
    for i in range(n):
        color = GREEN if i == 0 else ("#B8433C" if i % 2 else "#26262B")
        wheel.add(AnnularSector(inner_radius=radius * 0.62, outer_radius=radius, angle=TAU / n, start_angle=TAU * i / n,
                                stroke_color=DUST, stroke_width=0.8, fill_color=color, fill_opacity=1))
    wheel.add(Circle(radius=radius * 0.6, stroke_color=DUST, stroke_width=2, fill_color="#3A3027", fill_opacity=1))
    wheel.add(*[Line(ORIGIN, 0.42 * radius * np.array([np.cos(a), np.sin(a), 0]), color=GOLD, stroke_width=5) for a in np.arange(4) * TAU / 4])
    return wheel


def sight(player: Player, target: Mobject, color: str) -> Polygon:
    """A cone of vision from someone's eyes to everything they can see."""
    eyes = player.whites.get_center()
    side = 1 if target.get_x() > eyes[0] else -1
    edge = target.get_left if side > 0 else target.get_right
    return Polygon(eyes, [edge()[0], target.get_top()[1], 0], [edge()[0], target.get_bottom()[1], 0], stroke_width=0,
                   fill_color=color, fill_opacity=0.22).set_z_index(-1)


class KindOfGame(NarratedScene):
    def construct(self):
        self.chapter()
        self.chess()
        self.roulette()
        self.where_is_poker()
        self.secrets()
        self.life()

    def chess(self):
        board = self.board = chess_board()
        blue, red = Player("Blue", "thinking", 1.7, (1, -0.2)).move_to([-5, 0, 0]), Player("Red", "thinking", 1.7, (-1, -0.2)).move_to([5, 0, 0])
        cones = VGroup(sight(blue, board, BLUE), sight(red, board, RED))
        with self.say("kind1") as b:
            b.until("chess")
            self.play(FadeIn(board, scale=0.95), FadeIn(blue), FadeIn(red), run_time=0.7)
            self.play(FadeIn(cones), run_time=0.7)
            self.hold(1.0)
            queen = board[1][9]
            self.sfx("tick")
            self.play(queen.animate.shift(RIGHT * 3 * 0.52), run_time=0.7)  # out of the bishop's way, with check
            b.until("secrets", 0.3)
            self.play(cones.animate(rate_func=there_and_back).set_opacity(0.42), run_time=0.9)
            self.play(red.feel("sad", (-1, -0.4)), blue.feel("happy", (1, -0.2)), run_time=0.7)
        self.play(FadeOut(VGroup(blue, red, cones)), board.animate.scale(0.42).move_to([-5.2, -0.3, 0]), run_time=0.7)

    def roulette(self):
        wheel = self.wheel = roulette()
        ball = Dot(radius=0.12, color=WHITE).move_to(wheel.get_center() + RIGHT * 1.75)
        blue = Player("Blue", "calm", 1.7, (-1, 0)).move_to([4.6, -0.2, 0])
        with self.say("kind2") as b:
            b.until("roulette")
            self.play(FadeIn(wheel, scale=0.9), FadeIn(ball), FadeIn(blue), run_time=0.6)
            self.sfx("roll", 0.6)
            spin = lambda m, a: m.move_to(wheel.get_center() + (1.75 - 0.38 * smooth(max(0, a * 1.4 - 0.4))) * np.array(
                [np.cos(-22 * rate_functions.ease_out_quad(a)), np.sin(-22 * rate_functions.ease_out_quad(a)), 0]))
            self.play(UpdateFromAlphaFunc(ball, spin), Rotate(wheel, 1.6, rate_func=rate_functions.ease_out_quad), rate_func=linear,
                      run_time=max(2.5, b.left_until("changes") - 0.6))
            b.until("changes")
            self.play(blue.feel("bored"), run_time=0.4)
        wheel.add(ball)
        self.play(FadeOut(blue), wheel.animate.scale(0.5).move_to([5.2, -0.3, 0]), run_time=0.7)

    def where_is_poker(self):
        line = Line([-3.6, -0.3, 0], [3.6, -0.3, 0], color=DUST, stroke_width=5)
        ends = VGroup(note("all thinking", 30).next_to(self.board, DOWN, buff=0.35), note("all luck", 30).next_to(self.wheel, DOWN, buff=0.35))
        card = CardMob("As", 1.5).move_to([0, 1.0, 0])
        mark = VGroup(card, pointer([0, 0.2, 0], [0, -0.2, 0], CREAM, 0.001))
        with self.say("kind3", gap=0.2) as b:
            self.play(Create(line), FadeIn(ends), run_time=0.5)
            b.until("poker")
            self.play(FadeIn(mark, shift=DOWN * 0.3), run_time=0.5)
            self.pose("Where does poker go?", at=UP * 3.1, size=44)
            self.play(mark.animate.shift(LEFT * 3), run_time=0.7)
        self.think(5.0, Succession(mark.animate(run_time=2.0).shift(RIGHT * 6), mark.animate(run_time=1.6).shift(LEFT * 5), mark.animate(run_time=1.2).shift(RIGHT * 2)))
        with self.say("kind4") as b:
            glow = VGroup(Line([-3.6, -0.3, 0], [0, -0.3, 0], color=BLUE, stroke_width=10), Line([3.6, -0.3, 0], [0, -0.3, 0], color=RED, stroke_width=10))
            b.until("both", 0.3)
            self.play(Create(glow), run_time=0.7)
            b.until("luck", 0.5)
            deck = card_row("?? ?? ??", 1.5, -0.9).move_to([2.2, 1.0, 0])
            self.play(FadeIn(deck), run_time=0.3)
            self.sfx("card")
            self.play(Rotate(self.wheel, 1.2), deck[0].animate.shift(LEFT * 0.9 + UP * 0.12).rotate(0.1), run_time=0.7)
            b.until("you", 0.2)
            hand = Player("Blue", "thinking", 1.4, (1, 0.4)).move_to([-2.2, 0.85, 0])
            self.play(FadeIn(hand, shift=RIGHT * 0.4), self.board.animate(rate_func=there_and_back).scale(1.1), run_time=0.7)
        self.clear_all(0.5)

    def secrets(self):
        blue, red = Player("Blue", "calm", 2.0, (1, -0.2)).move_to([-5.7, 0.1, 0]), Player("Red", "calm", 2.0, (-1, -0.2)).move_to([5.7, 0.1, 0])
        mine, yours = card_row("Kd 8c", 2.1).move_to([-2.1, -0.1, 0]), card_row("Qs Qh", 2.1).move_to([2.1, -0.1, 0])
        mine_back, yours_back = card_row("?? ??", 2.1).move_to(mine), card_row("?? ??", 2.1).move_to(yours)
        see = lambda p, m, c: sight(p, m, c)
        wall = DashedLine([0, 2.4, 0], [0, -2.4, 0], color=DUST, stroke_width=4)
        turn = lambda a, z: AnimationGroup(FadeOut(a, run_time=0.35), FadeIn(z, run_time=0.35))
        with self.say("kind5") as b:
            self.play(FadeIn(blue), FadeIn(red), run_time=0.5)
            self.deal(*mine_back, *yours_back)
            b.until("secret", 0.2)
            self.play(Create(wall), run_time=0.5)
            cone = see(blue, mine, BLUE)
            self.play(turn(mine_back, mine), FadeIn(cone), blue.feel("happy", (1, -0.3)), run_time=0.5)
            b.until("yours", 1.6)
            cone2 = see(red, yours, RED)
            self.play(turn(mine, mine_back), FadeOut(cone), turn(yours_back, yours), FadeIn(cone2), red.feel("sly", (-1, -0.3)), blue.feel("calm", (1, 0)), run_time=0.6)
            b.until("missing", 0.9)
            self.play(turn(yours, yours_back), FadeOut(cone2), blue.feel("thinking", (1, 0.1)), red.feel("thinking", (-1, 0.1)), run_time=0.6)

    def life(self):
        blue = Player("Blue", "thinking", 2.0, (0.9, 0.5)).move_to([-5, -1.0, 0])
        backs = card_row("?? ?? ??", 2.6, 0.7).move_to([1.4, 0.5, 0])
        names = VGroup(*[note(t, 34, CREAM).next_to(c, DOWN, buff=0.3) for t, c in zip(("a job", "a business", "a big move"), backs)])
        with self.say("kind6", gap=0.7) as b:
            b.until("life", 0.7)  # hold the two hidden hands through "that's the heart of it"
            self.clear_all(0.5)
            self.play(FadeIn(blue), run_time=0.4)
            self.deal(*backs, run_time=1.2)
            self.play(LaggedStart(*[FadeIn(n) for n in names], lag_ratio=0.9), run_time=2.2)
            b.until("know", 0.2)
            face = CardMob("Th", 2.6).move_to(backs[0])
            self.sfx("card")
            self.play(FadeOut(backs[0]), FadeIn(face), FadeIn(sight(blue, face, BLUE)), blue.feel("calm", (1, 0.6)), run_time=0.6)
            ask = handwritten("Is this a good bet?", 46, CREAM).move_to([1.4, -2.75, 0])
            self.play(Write(ask), run_time=1.0)
        self.clear_all()


class Stakes(NarratedScene):
    def construct(self):
        self.chapter()
        t = self.t = PokerTable()
        purse = {w: chips(50, w, 0.44) for w in t.players}
        for w, xy in {"Red": (-3.0, 0.85), "Green": (0, 1.45), "Purple": (3.0, 0.85), "Blue": (-1.0, -2.35)}.items():
            purse[w].move_to([*xy, 0])
        ring = DashedVMobject(Ellipse(width=2.6, height=1.3, color=GOLD, stroke_width=4), num_dashes=28).move_to(t.CENTRE)
        with self.say("stakes1") as b:
            b.until("table", 0.3)
            self.play(FadeIn(t), run_time=0.8)
            self.sfx("chips")
            self.play(LaggedStart(*[FadeIn(p, shift=DOWN * 0.3) for p in purse.values()], lag_ratio=0.25), run_time=1.0)
            b.until("middle", 0.6)
            self.play(Create(ring), run_time=0.7)
            given = VGroup(*[p[-2:].copy() for p in purse.values()])
            self.sfx("chips", 1.0, 0.4)
            self.play(LaggedStart(*[g.animate.move_to(t.CENTRE + np.array([(i - 1.5) * 0.46, 0, 0])) for i, g in enumerate(given)], lag_ratio=0.12),
                      *[p.look_at(t.CENTRE) for p in t.players.values()], run_time=0.9)
            b.until("pot")
            label = words("the pot", 40, GOLD).next_to(ring, DOWN, buff=0.2)
            self.play(FadeIn(label, shift=UP * 0.1), run_time=0.4)

        spot = np.array([1.2, -2.8, 0])
        with self.say("stakes2", gap=0.2) as b:
            self.play(FadeOut(given), FadeOut(label), run_time=0.5)
            for i, junk in enumerate(("9d 3c", "8s 2h", "Jc 4d", "Tc 5h")):
                c = card_row(junk, 1.25).move_to(spot)
                self.sfx("card", 0.8)
                self.play(FadeIn(c, shift=DOWN * 0.8), run_time=0.35)
                self.hold(0.5)
                self.sfx("fold", 0.5)
                self.play(c.animate.shift(UP * 2.4).scale(0.4).set_opacity(0), t.blue.feel("bored" if i else "sad"), run_time=0.45)
                self.remove(c)
            b.until("smart", 0.3)
            self.pose("It's free to wait.", "What would you do?", at=[4.2, -2.75, 0], size=36)
        self.think(5.0, Succession(Wait(1.5), t.blue.blink(), Wait(1), t.green.blink()))

        with self.say("stakes3") as b:
            b.until("wait")
            self.play(*[p.feel("bored") for p in t.players.values()], run_time=0.4)
            b.until("aces", 0.3)
            aces = card_row(ACES, 1.25).move_to(spot)
            self.deal(*aces)
            self.play(t.blue.feel("happy", (1, 0)), run_time=0.3)
            b.until("play", 1.2)
            z = VGroup(*[italic("z", s, DUST).next_to(p, UP, buff=0.02).shift(RIGHT * (0.45 + 0.22 * k) + UP * 0.22 * k)
                         for p in (t.red, t.purple) for k, s in enumerate((26, 34, 44))])
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in z], lag_ratio=0.2), t.blue.feel("sad"), run_time=1.0)

        hand = Hand(("Red", "Green", "Purple", "Blue"))
        small, big = (t.bet_at(a.player, a.paid) for a in hand.log)
        small.move_to([-1.7, 0.0, 0]), big.move_to([0.9, 0.2, 0])
        with self.say("stakes4") as b:
            self.play(FadeOut(z), FadeOut(aces), FadeOut(ring), *[p.feel("calm", t._inward(w)) for w, p in t.players.items()], run_time=0.5)
            b.until("pay", 0.3)
            self.play(t.red.feel("worried", (0.7, -0.6)), t.green.feel("worried", (0, -1)), run_time=0.4)
            b.until("small", 0.4)
            coins = purse["Red"][-2:].copy()
            self.sfx("chips", 0.9, 0.3)
            s_name = note("small blind", 30, RED).next_to(small, DOWN, buff=0.18)
            self.play(Transform(coins, small), run_time=0.6)
            self.play(FadeIn(s_name), run_time=0.3)
            b.until("big", 0.4)
            coins2 = purse["Green"][-4:].copy()
            self.sfx("chips", 0.9, 0.3)
            b_name = note("big blind", 30, GREEN).next_to(big, DOWN, buff=0.18)
            self.play(Transform(coins2, big), run_time=0.6)
            self.play(FadeIn(b_name), run_time=0.3)
            b.until("costs", 1.8)
            self.play(t.blue.look_at(t.CENTRE), t.purple.look_at(t.CENTRE), Indicate(VGroup(coins, coins2), 1.25, color=None), run_time=0.8)
            b.until("costs")
            self.sfx("tick")
            self.play(purse["Blue"][-1].animate.shift(UP * 1.2).set_opacity(0), t.blue.feel("worried"), run_time=0.6)

        with self.say("stakes5", gap=0.6) as b:
            self.play(FadeOut(VGroup(coins, coins2)), *[p.feel("calm") for p in t.players.values()], run_time=0.4)
            order = ["Red", "Green", "Purple", "Blue"]
            spots = {"Red": (-3.0, -0.35), "Green": (0, 0.55), "Purple": (3.0, -0.35), "Blue": (0, -1.45)}
            at = lambda w: np.array([*spots[w], 0])
            self.play(s_name.animate.move_to(at("Red")).set_color(CREAM), b_name.animate.move_to(at("Green")).set_color(CREAM), run_time=0.4)
            for k in range(1, 4):
                self.sfx("tick", 0.8)
                self.play(s_name.animate(path_arc=-0.9).move_to(at(order[k % 4])), b_name.animate(path_arc=-0.9).move_to(at(order[(k + 1) % 4])),
                          t.players[order[k % 4]].feel("worried"), t.players[order[k - 1]].feel("happy"), run_time=0.6)
                self.hold(0.35)
        self.clear_all()
