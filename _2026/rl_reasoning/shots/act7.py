"""Act 7, "Stamped in": where it stands, what is still dark, and the way home."""
from shots.cast import *
from shots.act1 import disc
from shots.act3 import PG
from shots.act5 import veil


@lru_cache(4)
def triangles(angles=(0, 17, 41, 63), s=118):
    """Triangles of side s added to each other at different tilts: 3^k dots, and every line drawn is exactly s long.
    An illustration of 'many equal distances', not the model's own construction."""
    P = np.zeros((1, 2)); E = []
    for k, a in enumerate(angles):
        T = s / math.sqrt(3) * np.array([(math.cos(math.radians(a + 120 * i + 90)), math.sin(math.radians(a + 120 * i + 90))) for i in range(3)]); n = len(P); P = np.concatenate([P + t for t in T]); E = [(i + n * m, j + n * m, d) for m in range(3) for i, j, d in E] + [(i + n * m, i + n * ((m + 1) % 3), k) for i in range(n) for m in range(3)]
    return P, E


@shot
def a7_now(f):
    pr, qt, none, right = f.at(1), f.at(2), f.at(3), f.cue("right."); k = "unitdist"; PX = 2300; pt = lambda x, y: f.page_xy(k, x, y, PX, 0, 1080); cx, cy_ = pt(870, 1640); tx, ty = pt(850, 470)
    cam = f.cam((0, Cam(-30, 60, 1.25, tilt=22, roll=-4)), (f.cue("1946.") - .2, Cam(0, 0, 1.08, tilt=16, roll=-1)), (pr - .2, Cam(0, 0, 1.1, tilt=14, roll=0)), (pr + .6, Cam(tx, ty + 60, 1.12, tilt=24, roll=2)), (qt - .15, Cam(tx, ty + 90, 1.2, tilt=21, roll=1)), (qt + .8, Cam(cx, cy_ - 20, 1.62, tilt=12, roll=-1)), (none - .25, Cam(cx, cy_ + 10, 1.7, tilt=10, roll=-.5)), (none + .5, Cam(0, 2000, 1.0, tilt=15, roll=1)), (right - .5, Cam(0, 2000, 1.04, tilt=13, roll=0)), (right + .6, Cam(0, 1965, 1.38, tilt=15, roll=-2)), (f.dur, Cam(0, 1965, 1.46, tilt=18, roll=-6, yaw=5)))
    def grid(oy, p, col, a=1.0, fade=0.0):
        n, s = 6, 118; c = lambda i, j: ((i - 2.5) * s, oy + (j - 2.5) * s)
        for i in range(n):
            for j in range(n):
                t = (i + j) / 10
                for di, dj in ((1, 0), (0, 1)):
                    if i + di < n and j + dj < n: f.ink(P_line(*c(i, j), *c(i + di, j + dj), 6), col, 4.5, clamp(p * 2.2 - t), a * (1 - fade), wob=.4, seed=i * 7 + j)
        for i in range(n):
            for j in range(n): f.dot(*c(i, j), 13 * clamp(p * 6 - (i + j) / 4), INK, a * (1 - fade))
    if f.t < pr + .7:
        with f.sheet(cam):
            grid(-60, f.p(-.35, 2.6, clamp), BLUE); f.ink(P_line(-295, 300, -177, 300, 6), ORANGE, 7, f.p(f.cue("question"), .5)); [f.ink(P_line(x, 286, x, 314, 4), ORANGE, 5, f.p(f.cue("question"), .3)) for x in (-295, -177)]
            f.text("exactly 1", -150, 316, 56, ORANGE, align="l", p=f.p(f.cue("question") + .2, .6))
    if pr - .4 < f.t < none + .7: f.page(cam, k, PX, 0, 1080, hl={"title": f.p(pr + .5, .9, ease_io), "cot": f.p(qt + .5, max(none - qt - 1.3, 1.5), clamp)})
    if f.t > none - .4:
        u = f.p(right - .35, 1.0, ease_io); P, E = triangles(); Q = P + [0, 1950]
        with f.sheet(cam):
            if u < 1: grid(1950, f.p(none - .2, .8, clamp), BLUE, 1, u)
            if u > 0:
                pal = [BLUE, GREEN, (90, 140, 240), (40, 150, 170)]
                for i, j, d in E: f.ink(P_line(*Q[i], *Q[j], 6), pal[d], 3.4, clamp(u * 2.6 - d * .4), .8, wob=.3, seed=i + d)
                for q in Q: f.dot(q[0], q[1], 9, INK, u)
                f.pulse(0, 1950, right, 200, 1100, 1.7, GREEN, 26); f.credit("an illustration, not the model's own construction")
    f.dof(420, 1350, 6, 7)
    if f.t < pr + .1: f.text("how many pairs can be one apart?", W / 2, 330, 62, INK, p=f.p(f.cue("question") - .1, 1.1), a=1 - f.p(pr - .2, .3)); f.text("Paul Erdős, 1946", W / 2, 408, 40, ORANGE, "cap", p=f.p(f.cue("Paul"), .8), a=1 - f.p(pr - .2, .3))
    if f.t > none: f.text("no better than a grid?", W / 2, 330, 84, INK, p=f.p(none + .3, .9), a=1 - f.p(right - .5, .3)); f.text("better", W / 2, 350, 150, GREEN, p=f.p(right - .1, .5))


@shot
def a7_limits(f):
    b1, b2, b3, b4 = (f.at(i) for i in range(1, 5)); F_, E_ = "faithful", "impossible_edit"; X1, X2, X3 = 2200, 4400, 6600; q1 = lambda x, y: f.page_xy(F_, x, y, X1, 0, 1080); q2 = lambda x, y: f.page_xy(E_, x, y, X2, 0, 1080); tx, ty = q1(850, 305); rx, ry = q1(850, 1010); ex, ey = q2(850, 1880)
    cam = f.cam((0, Cam(0, 0, 1.1, tilt=30, roll=-4)), (b1 - .2, Cam(0, -60, 1.18, tilt=26, roll=-2)), (b1 + .6, Cam(tx, ty + 210, 1.32, tilt=20, roll=2)), (b2 - .15, Cam(tx, ty + 200, 1.4, tilt=16, roll=1)), (b2 + .7, Cam(rx, ry - 40, 1.75, tilt=13, roll=-1)), (b3 - .25, Cam(rx, ry - 20, 1.82, tilt=11, roll=0)), (b3 + .5, Cam(ex, ey - 100, 1.5, tilt=16, roll=2)), (b4 - .25, Cam(ex, ey - 110, 1.6, tilt=12, roll=1)), (b4 + .5, Cam(X3, -60, 1.0, tilt=20, roll=-2)), (f.dur, Cam(X3, -40, 1.1, tilt=14, roll=1)))
    if f.t < b1 + .7:
        with f.card(cam, 0, 0, 1000, 1700, 6, 2):
            for i in range(20): scrawl(f, -420, -740 + i * 76, 840 if i % 5 != 4 else 460, 700 + i, 1, INK, 3.4, .75)
        lx, ly = 540 + 210 * math.sin(f.t * 1.5 - .6), 760 + 170 * math.cos(f.t * 1.1); k = f.p(-.2, .9, smooth) * (1 - f.p(b1 - .1, .5)); R = 330
        g = skia.GradientShader.MakeRadial(skia.Point(lx, ly), R * 2.2, [rgba((8, 10, 24), .0), rgba((8, 10, 24), .05 * k), rgba((8, 10, 24), .90 * k)], [0, .28, 1]); f.c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=g))
    if b1 - .4 < f.t < b3 + .6: f.page(cam, F_, X1, 0, 1080, hl={"title": f.p(b1 + .5, 1.3, ease_io), "reveal": f.p(b2 + .7, 1.5, ease_io)})
    if b3 - .4 < f.t < b4 + .6: f.page(cam, E_, X2, 0, 1080, hl={"edit": f.p(b3 + .6, 1.4, ease_io)})
    if f.t > b4 - .4:
        cards = [("Is this poem any good?", -190, -520, -4), ("Should I take the job?", 200, -330, 3), ("Was that kind?", -230, -130, 2), ("What should we build?", 190, 70, -3), ("Do you still love me?", -170, 270, 4)]
        for i, (s, x, y, r) in enumerate(cards):
            p = f.p(b4 - .15 + i * .17, .5, overshoot)
            if p <= 0: continue
            with f.card(cam, X3 + x, y + 60 * (1 - p), 540, 150, 10 + 90 * (1 - p), r, a=clamp(p)):
                f.text(s, -246, 15, 42, INK, align="l"); f.ink(P_rect(196, -28, 246, 22), GREY, 4, 1, wob=.6, seed=i); b = f.p(f.cue("answer", 4) - .1 + i * .06, .3); f.text("?", 222, 14, 44 * max(b, .01), RED, "itb", a=clamp(b * 2))
    f.dof(420, 1350, 7, 7)
    if f.t < b1: f.text("still dark", W / 2, 330, 110, WHITE, p=f.p(f.cue("dark.") - .15, .6), a=f.p(.2, .4) * (1 - f.p(b1 - .3, .25)))


def _tile(f, cam, i, x, y, on, p):
    """Four small windows: the cat, the checkers player, the chatbot, the machine that says wait."""
    if p <= 0: return
    w, h = 400, 330; col = mixc((250, 250, 246), (255, 255, 255), on)
    with f.card(cam, x, y, w * p, h * p, 8 + 40 * on, (-1.2, .9, .8, -1)[i], col=col, shadow=.26 + .1 * on):
        c = f.c; c.save(); c.scale(p, p); a = .38 + .62 * on
        with f.fade(a):
            if i == 0:
                for u in range(8): f.ink(P_line(-160 + u * 46, -130, -160 + u * 46, 110, 6), (150, 152, 158), 4, 1, wob=.5, seed=u)
                c.save(); c.translate(-10, 112); cat(f, .92, .5 + .4 * math.sin(f.t * 5) * on, tail=f.t * 3); c.restore(); f.ink(P_line(-185, 114, 185, 114), INK, 4)
            elif i == 1:
                s = 62
                for r in range(4):
                    for q in range(5): f.fill(P_rect(-155 + q * s, -124 + r * s, -155 + (q + 1) * s, -124 + (r + 1) * s, 2), (44, 48, 58) if (r + q) % 2 else (226, 222, 210))
                j = 124 * ss(.1, .7, on) ; f.dot(-124 + 31 + j - 31, 93 - j + 0, 24, RED); f.dot(-124 + 62 * 3, -31 + 62 - 0, 24, (240, 240, 236)); f.ring(-124 + 186, 31, 24, INK, 3, .8, 0)
            elif i == 2:
                b = P_rect(-160, -110, 130, 40, 6); f.fill(b, BLUE, .13); f.ink(b, BLUE, 4.5, 1, wob=.6); f.ink(P_poly([(-110, 40), (-130, 84), (-70, 42)], 6), BLUE, 4.5); f.text("Of course!", -14, -44, 58, BLUE); f.text("Here's how.", -14, 14, 46, BLUE)
            else:
                f.ink(P_curve([(-150, 110), (-120, 20), (-40, -20), (20, -90)], 14), GREY, 4, 1); f.ink(P_curve([(20, -90), (0, -10), (60, 20), (140, -60), (150, -110)], 14), BLUE, 7, .25 + .75 * on); f.dot(-150, 110, 9, INK); f.text("wait", 60, 96, 86, BLUE)
        c.restore()


@shot
def a7_line(f):
    one, tl, tr, fi = f.cue("one", 0), f.at(1), f.at(2), f.at(3); cues = [f.cue("cat."), f.cue("checkers"), f.cue("chatbot."), f.cue("machine")]; T, S, Pz = f.cue("Try"), f.cue("Score"), f.cue("Push."); fs = f.cue("fish.") - .35; sz = 74
    cam = f.cam((0, Cam(0, 20, 1.02, tilt=22, roll=-4)), (tl - .2, Cam(0, 0, 1.12, tilt=12, roll=-1)), (tl + .7, Cam(0, 250, .98, tilt=13, roll=1, cy=-210)), (fi - .1, Cam(0, 250, 1.0, tilt=10, roll=0, cy=-210)), (f.dur, Cam(0, 245, 1.03, tilt=8, roll=-1, cy=-210)))
    with f.sheet(cam):
        f.pulse(0, -60, .1, 80, 1300, 2.0, BLUE, 26, .45); Y = -40
        blink = lambda t0: f.p(t0 - .1, .25) * (1 - f.p(t0 + .55, .5)); g, r_, j = blink(T), blink(S), blink(Pz); R = f.p(fi, .6)
        keep = 1 - .75 * f.p(fi + .1, .6); parts = {"g": f.p(-.1, 1.4), "R": f.p(.5, .5), "E": f.p(.8, .6), "J": f.p(1.0, .6), "q": f.p(1.0, .4)}; b = tex_part_box(PG, "R", sz); rx = (b[0] + b[2]) / 2
        base = lambda c, h: mixc(c, ORANGE, 0) if h < .01 else c
        lab = {"g": BLUE, "R": ORANGE, "J": INK, "E": INK, "q": INK}; f.math(PG, 0, Y, sz, INK, parts={**parts, "R": 0}, cols=lab, a=keep)
        for name, h, txt, c in (("g", g, "try", BLUE), ("R", r_, "score", ORANGE), ("J", j, "push", INK)):
            if h > 0: bb = tex_part_box(PG, name, sz); f.ink(P_rect(bb[0] - 16, Y - 70, bb[2] + 16, Y + 40), c, 5, h, h, wob=1); f.text(txt, (bb[0] + bb[2]) / 2, Y - 100, 64, c, a=h)
        m = f.p(fs, .7, ease_io); k = 1 + .9 * R; f.math("R", rx, Y + 14 * R, sz * k, ORANGE, p=parts["R"], a=1 - m)
        if m > 0: fish(f, lerp(rx, 0, m), Y - 60 * m, .4 + 1.5 * m, a=ss(0, .4, m), p=1)
        f.pulse(0, Y - 60, fs + .5, 90, 1000, 1.6, ORANGE, 26)
    pos = [(-222, 230), (222, 230), (-222, 600), (222, 600)]; who = ["a cook with a fish", "the rules of a game", "people, and their taste", "an answer key"]
    for i in range(4):
        on = f.p(cues[i] - .1, .4); hold = lerp(1 - .5 * (f.p(cues[i + 1] - .1, .4) if i < 3 else 0), 1, f.p(tr - .1, .5)); _tile(f, cam, i, *pos[i], on * hold, f.p(tl - .15 + i * .07, .5, overshoot))
        w = f.p(fi + .3 + i * .22, .5)
        if w > 0:
            with f.sheet(cam, 50): x, y = pos[i]; f.fill(P_rect(x - 196, y + 98, x + 196, y + 164, 4), (255, 250, 242), .96 * w); f.text(who[i].replace("a cook", "a man"), x, y + 144, 39, ORANGE, p=w)
    f.dof(330, 1420, 4, 4)


@shot
def a7_home(f):
    pull, opn, b1, wd, up, b2, b3, st = f.cue("pulled"), f.cue("door"), f.at(1), f.cue("word"), f.cue("score"), f.at(2), f.at(3), f.cue("stamped"); t = f.t; X2, Y2 = 1130, 640; FX, FY = 1150, 5200
    F = forest(8, 6, 250, 190, 13, 470); leaf = F.leaf_near(150); full = F.polyline(leaf); wx, wy = F.nodes[F.chain(leaf)[3]]; lx, ly = F.nodes[leaf]; end = b3 - .3
    cam = f.cam((0, Cam(0, 60, 1.12, tilt=64, yaw=14, roll=1.5, cy=60)), (opn, Cam(20, 90, 1.22, tilt=62, yaw=4, cy=60)), (b1 - .15, Cam(60, 200, 1.12, tilt=60, yaw=-6, cy=40)), (b1 + .8, Cam(X2 + 30, Y2 - 520, .92, tilt=40, yaw=6, cy=0)), (wd, Cam(X2 + wx * .4, Y2 + wy + 160, 1.12, tilt=36, yaw=3, cy=0)), (b2 - .1, Cam(X2 + lx * .3, Y2 + ly + 420, .98, tilt=34, yaw=-3, cy=0)), (b2 + .9, Cam(592, 10, .55, tilt=44, yaw=-2, cy=-90)), (end, Cam(592, 10, .578, tilt=44, yaw=2, cy=-90)))
    if t < end + .3:
        drop = opn + .05; door = ss(0, 1, (t - drop) / .5); lp = ss(0, 1, (t - pull) / .25) * (1 - .5 * ss(0, 1, (t - pull - .4) / .5)); a = 1 - f.p(end, .3)
        with f.fade(a):
            with f.sheet(cam):
                f.pulse(0, 190, drop + .3, 80, 1100, 1.6, ORANGE, 30, .5); fish(f, 350, 400, 1.15)
            crate(f, cam, p=1, door=door, part="back", loop=lp); go = ss(drop + .5, drop + 2.4, t); x = lerp(34, 250, max(0, go * 1.7 - .7)); y = go * 420; r = ss(pull - .6, pull - .1, t) * (1 - ss(drop + .1, drop + .5, t)); x0 = lerp(-60, 34, ss(pull - .9, pull - .3, t)); x = x0 if go == 0 else x
            with f.sheet(cam): f.fill(P_arc(x + 40, y + 24, 105, ry=36), (10, 12, 20), .2, 12)
            def draw():
                with f.upright(cam, x, y + 10): cat(f, .92, r, (0, 0), r, tail=t * 3, blink=(t % 3.1) < .1)
            if y < 190: draw()
            crate(f, cam, p=1, door=door, part="front", loop=lp)
            if y >= 190: draw()
            if t > b1 - .3:
                c2 = replace(cam, x=cam.x - X2, y=cam.y - Y2); u = lerp(0, .55, f.p(b1 + .1, max(wd - b1, .3), ease_io)) if t < f.cue("by", 1) else lerp(.55, 1, f.p(f.cue("by", 1), max(up - f.cue("by", 1), .4), ease_io)); hot = f.p(up, .5)
                with f.sheet(c2):
                    F.draw(f, c2, a=.6, grow=f.p(b1 - .3, .9, clamp)); f.ink(trim(full, 0, u), BLUE, 8 + 6 * hot, 1, 1, wob=.5, seed=2, taper=False); tip = along(full, u); f.dot(*tip, 18, BLUE); g = f.p(up - .05, .4, overshoot); f.dot(lx, ly, 40 * g, ORANGE); f.math("+1", lx, ly + 14, 38 * max(g, .01), WHITE); f.pulse(lx, ly, up, 40, 900, 1.6, ORANGE, 26)
                with f.upright(c2, wx, wy): f.text("wait", -90, -20, 110, BLUE, p=f.p(wd - .05, .4), halo=.6)
    if t > end - .1:                                                # the plain of small blue dots, and one ring that never quite stops
        a = f.p(end - .1, .6); v = t - st; c3 = f.cam((0, Cam(0, -120, 1.1, tilt=52, roll=-2, cy=120)), (end, Cam(0, -120, 1.1, tilt=52, roll=-2, cy=120)), (f.dur, Cam(0, -260, .74, tilt=62, roll=1.5, yaw=10, cy=150)))
        P = np.array([(x * 74 + (y % 2) * 37, y * 64) for y in range(-34, 14) for x in range(-17, 18)], float); r = np.hypot(P[:, 0], P[:, 1]); fr = np.maximum(v, 0) * 520; amp = 120 * np.exp(-max(v, 0) * .32) if v > 0 else 0
        env = np.exp(-((r - fr) / 130) ** 2); z = amp * env * np.cos((r - fr) / 52) + 4 * np.sin(t * 1.1 + r / 160); q, s = c3.project(np.c_[P, z + 6]); o = np.argsort(q[:, 1])
        with f.sheet(c3): f.pulse(0, 0, st, 40, 1500, 2.6, ORANGE, 40, .5); f.pulse(0, 0, st + .5, 40, 1200, 2.6, ORANGE, 24, .35)
        for i in o:
            x, y = q[i]
            if -20 < x < W + 20 and 560 < y < H + 20 and r[i] > 20: e = clamp(env[i] * (v > 0) * 1.3); f.dot(x, y, (6.2 + 5 * e) * s[i], mixc(BLUE, ORANGE, e), a * ss(560, 860, y))
        h = f.p(st, .4); f.ball(c3, 0, 0, 40, 40, mixc(BLUE, ORANGE, h), a)
        f.dof(760, 1420, 7, 8); f.text("stamped in", W / 2, 520, 190, ORANGE, p=f.p(st - .05, .5)); return
    f.dof(330, 1440, 6, 7)
