from shots.cast import *

SOFT = (120, 124, 132)
WATER = (206, 219, 230)


# ------------------------------------------------------------------ small props of this act
def lines(f, x, y, w, n, gap=30, col=PALE, width=7, p=1.0, seed=1):
    """Ghost lines of writing: an answer nobody needs to read."""
    r = np.random.default_rng(seed).uniform(.62, 1, n); r[-1] *= .6
    for i in range(n):
        f.ink(P_line(x, y + i * gap, x + w * r[i], y + i * gap), col, width, clamp(p * n - i), .9, wob=.5, seed=seed * 13 + i)


def stroke(f, pts, w, col, a=1.0, p=1.0):
    """A thick, even pen line with round ends."""
    if p <= 0 or a <= 0: return
    f.c.drawPath(skpath(trim(np.asarray(pts, float), 0, p)), skia.Paint(AntiAlias=True, Color=rgba(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))


def check(f, x, y, r, p=1.0, w=9, col=ORANGE):
    stroke(f, P_poly([(x - r, y), (x - r * .25, y + r * .75), (x + r * 1.1, y - r * .9)], 10), w, col, 1, p)


def eye(f, x, y, w, opened, look=(0, 0), col=BLUE, a=1.0):
    """An ink eye. opened 0..1 lifts the lid; look moves the iris."""
    h = w * .27 * opened; u = np.linspace(-1, 1, 40)
    up, lo = np.c_[x + u * w / 2, y - h * (1 - u ** 2) ** .8], np.c_[x + u * w / 2, y + h * .8 * (1 - u ** 2) ** .9]
    if opened > .05:
        c = f.c; c.save(); c.clipPath(skpath(np.r_[up, lo[::-1]], True), doAntiAlias=True)
        f.fill(np.r_[up, lo[::-1]], (253, 253, 250), a); ix, iy, r = x + look[0], y + look[1], w * .165
        f.dot(ix, iy, r, col, a); f.dot(ix, iy, r * .48, (12, 14, 22), a); f.dot(ix - r * .35, iy - r * .38, r * .2, WHITE, a)
        f.ink(P_arc(ix, iy, r, n=40), mixc(col, (0, 0, 0), .4), 4, 1, a, wob=.4); c.restore()
    f.ink(up, INK, 8, 1, a, wob=.5, seed=3); f.ink(lo, INK, 5, 1, a, wob=.5, seed=4)
    for i, v in enumerate(np.linspace(-.72, .72, 6)):
        bx, by = x + v * w / 2, y - h * (1 - v * v) ** .8; f.ink(P_line(bx, by, bx + v * w * .10, by - w * .085 * (1.1 - abs(v) * .5) * (.35 + .65 * opened)), INK, 5, 1, a, wob=.2, seed=20 + i)


def hush(f, a=1.0):
    """Quiets the print under the caption: out of focus, and paler."""
    if a <= 0: return
    f.dof(0, 1330, 0, 7 * a, 110); g = lambda k: rgba((250, 243, 222), k * a)
    f.c.drawRect(skia.Rect(0, 1310, W, 1700), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 1310), skia.Point(0, 1700)], [g(0), g(.72), g(.72), g(0)], [0, .24, .60, 1])))


def night(f, a, x, y):
    """Night falls over whatever has been drawn, except for a pool of lamplight at screen (x, y)."""
    if a <= 0: return
    g = lambda c: rgba(mixc((255, 255, 255), c, a)); sh = skia.GradientShader.MakeRadial(skia.Point(x, y), 980, [g((255, 238, 196)), g((226, 206, 178)), g((62, 72, 134)), g((26, 36, 88))], [0, .16, .50, 1])
    f.c.save(); f.c.translate(x, y); f.c.scale(1, .55); f.c.translate(-x, -y); f.c.drawRect(skia.Rect(-W, -2 * H, 2 * W, 4 * H), skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kMultiply)); f.c.restore()


# ------------------------------------------------------------------ poem
POEM = ("The kettle ticks. The window fogs.", "You left your cup upon the shelf.", "I wash it, though it isn't mine,", "and pour the tea for just myself.")
SORRY = ("I'm sorry I was late.", "You waited in the rain,", "and I didn't call.")


@shot
def a4_poem(f):
    t1, t2, t3, t4 = (f.at(i) for i in (1, 2, 3, 4)); roll = t1 - .35; see = f.cue("see")
    cam = f.cam((0, Cam(0, -40, 1.25, tilt=46, yaw=-14, roll=-2, cy=-60)), (roll, Cam(20, -40, 1.36, tilt=44, yaw=-7, cy=-60)), (roll + 1.1, Cam(0, -170, 1.12, tilt=15, roll=-2)),
                (t3, Cam(0, -110, 1.04, tilt=10, roll=.5)), (t4, Cam(0, -80, 1.0, tilt=9, roll=1)), (f.dur, Cam(0, -60, 1.07, tilt=6, roll=-1)))
    out = ease_in(clamp((f.t - roll) / .9), 2)
    if out < 1:                                                    # the last game: one disc left, and it has won
        with f.fade(1 - ss(.55, 1, out)):
            with f.sheet(cam):
                for j in range(4):
                    for i in range(6):
                        g = f.p(-.2 + .03 * (i + j), .5)
                        if (i + j) % 2: f.fill([(-450 + i * 150, -340 + j * 150), (-300 + i * 150, -340 + j * 150), (-300 + i * 150, -190 + j * 150), (-450 + i * 150, -190 + j * 150)], (92, 70, 56), .82 * g)
                f.ink(P_rect(-450, -340, 450, 260), (70, 50, 40), 6, 1, wob=.5)
                f.pulse(-75, 35, f.cue("wins.") - .05, 60, 800, 1.5, ORANGE)
                pass
            x = -75 + 900 * out; hop = 60 * abs(math.sin(clamp(f.t / .5) * math.pi)) * (f.t < .5)
            q, _ = cam.project(np.c_[P_arc(x, 35, 58, n=36), np.full(36, 26 + hop)]); lo, _ = cam.project(np.c_[P_arc(x, 35, 58, n=36), np.full(36, 0 + hop)]); inn, _ = cam.project(np.c_[P_arc(x, 35, 38, n=30), np.full(30, 26 + hop)])
            f.fill(lo + [10, 14], (10, 12, 20), .25, 9); f.fill(lo, mixc(BLUE, (0, 0, 0), .45)); f.fill(q, BLUE); f.c.drawPath(skpath(inn, True), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=rgba((120, 155, 245))))
    for text, x, y, w, h, r, t0, ask in ((POEM, -30, -470, 800, 400, -2.5, t1 - .15, f.cue("poem?")), (SORRY, 60, -56, 610, 310, 2.5, t2 - .3, f.cue("apology?"))):
        u = f.p(t0, .6)
        if u <= 0: continue
        with f.card(cam, x, y + 500 * (1 - u), w, h, 90 * (1 - u), r + 8 * (1 - u), a=clamp(u * 3)):
            n = (f.t - t0 - .2) * 62
            for i, s in enumerate(text): f.typed(s, -w / 2 + 48, -h / 2 + 88 + i * 76, 39, INK, n - sum(map(len, text[:i])))
        with f.sheet(cam): f.text("?", x + w / 2 - 62, y + h / 2 - 26, 210, ORANGE, "itb", p=f.p(ask - .1, .35)); f.pulse(x + w / 2 - 62, y + h / 2 - 90, ask, 50, 420, 1.1, ORANGE, 16)
    rule = f.p(t3 - .1, 1.1, clamp) * (1 - ss(t4 - .3, t4, f.t))
    with f.sheet(cam):
        if rule > 0:
            with f.fade(1 - ss(t4 - .3, t4, f.t)): f.math(r"\text{score}\;=\;2\times\text{rhymes}\;+\;3\times\text{sorry}\;+\;\ldots", 0, 238, 49, INK, p=f.p(t3 - .1, 1.1, clamp)); f.strike(-400, 228, 410, 216, f.on("down.", .4, 3), 9)
        o = f.p(t4 + .05, .5, smooth)
        if o > 0:
            blink = 1 - .95 * math.exp(-((f.t - see + .28) / .07) ** 2); g = ss(see - .1, see + .5, f.t)
            eye(f, 0, 226, 330, o * blink, (lerp(-46, 38, ss(t4 + .5, t4 + 1.1, f.t)) * (1 - g) + 26 * g, -14 - 12 * g)); f.pulse(0, 226, see + .1, 120, 760, 1.5, BLUE)
    f.dof(330, 1400, 6, 5)
    f.text("won", W / 2, 520, 170, ORANGE, "it", p=f.on("wins.", .4), a=1 - ss(0, .25, out))


# ------------------------------------------------------------------ the one-legged robot
def up(a): return np.array([math.sin(a), -math.cos(a)])


def hopper_pose(th, c, foot=None):
    """Joints relative to the ankle: (toe, heel, ankle, knee, hip, head). th = lean of the whole body, c = crouch."""
    A = np.zeros(2); K = A + 105 * up(th + .72 * c); Hp = K + 100 * up(th - 1.15 * c); T = Hp + 150 * up(th + .8 * c); ft = th if foot is None else foot; d = np.array([math.cos(ft), math.sin(ft)])
    return np.array([A + 66 * d, A - 30 * d, A, K, Hp, T])


def backflip(u, height=330, back=-60, turns=1.0):
    """The whole flip, u in 0..1. Feet start at (0,0) and land at (back,0)."""
    if u < .24:
        c = ss(0, .15, u) * (1 - ss(.17, .24, u)); return hopper_pose(-.10 * ss(.15, .24, u), c, 0)
    if u > .76:
        c = .85 * ss(.76, .83, u) * (1 - ss(.85, 1, u)); return hopper_pose(.10 * (1 - ss(.76, .9, u)), c, 0) + [back, 0]
    v = (u - .24) / .52; th = -.10 - (2 * math.pi * turns - .2) * smooth(v) if turns == 1 else -.1 - 2 * math.pi * turns * smooth(v); c = .95 * math.sin(math.pi * v) ** .7
    P = hopper_pose(th, c); a, b = hopper_pose(-.10, 0, 0)[4], hopper_pose(.10, 0, 0)[4] + [back, 0]
    return P - P[4] + a + (b - a) * v + [0, -height * 4 * v * (1 - v)]


def topple(u, way=1):
    """An honest failure: it falls flat on its face (way=1), or half turns and lands on its head (way=-1)."""
    if way > 0:
        v = clamp(u / .7); th = 1.52 * ease_in(v, 2.2) - .10 * math.sin(clamp((u - .7) / .2) * math.pi); return hopper_pose(th, .25 * (1 - v), 0 if v < .5 else th) + [0, -14 * v]
    if u < .22: return hopper_pose(-.15 * ss(0, .2, u), ss(0, .13, u) * (1 - ss(.15, .22, u)), 0)
    v = clamp((u - .22) / .45); th = -.15 - 1.75 * v; P = hopper_pose(th, .5 * math.sin(math.pi * v)); hip = hopper_pose(-.15, 0, 0)[4] * (1 - v) + np.array([-90, -20]) * v + [0, -150 * 4 * v * (1 - v)]
    return P - P[4] + hip


def hopper(f, P, x, y, k=1.0, a=1.0, ghost=False):
    P = P * k + [x, y]; leg = SOFT if ghost else INK; tor = mixc(BLUE, (255, 255, 255), .3) if ghost else BLUE
    S = lambda i, j, c, w: stroke(f, P[[i, j]], w * k, c)
    f.c.saveLayerAlpha(None, int(255 * clamp(a))); S(0, 1, leg, 24); S(2, 3, leg, 24); S(3, 4, leg, 27); S(4, 5, tor, 38)
    if not ghost:
        for i in (2, 3, 4): f.dot(*P[i], 6.5 * k, WHITE)
    f.c.restore()


@shot
def a4_backflip(f):
    q, n0, sim = f.at(1), f.at(2), f.cue("simulated") - .25; choose = f.cue("backflip?") - .1; go = f.cue("robot") - .1; T = max(1.55, f.until(2) - go + .1); GY = 1330
    cards = .75; cx = 236
    cam = f.cam((0, Cam(0, -270, 1.12, tilt=24, roll=-3)), (cards + .5, Cam(0, -170, 1.02, tilt=15, roll=-1.5)), (q + .3, Cam(0, -90, 1.06, tilt=10, roll=.5)), (sim, Cam(0, -96, 1.09, tilt=8, roll=1)), (sim + .55, Cam(-20, GY - 330, 1.0, tilt=5, roll=1)), (f.dur, Cam(-40, GY - 320, 1.1, tilt=5, roll=-1.5)))
    if f.t < sim + .5:
        f.page(cam, "christiano_title", 0, -160, 1000, 0, hl={"title": f.on("2017,", 1.3), "preferences": f.p(q - .6, .8)}); hush(f)
    count = 900 * ease_io((f.t - n0 + .1) / max(.6, sim - n0)) if f.t > n0 - .1 else 1; pair = 0 if f.t < n0 - .1 else 1 + int((f.t - n0 + .1) / .17)
    for s in (-1, 1):
        u = f.p(cards + .12 * (s > 0), .55)
        if u <= 0 or f.t > sim + .5: continue
        with f.card(cam, s * cx, -40 + 420 * (1 - u), 440, 520, 26 + 120 * (1 - u), s * 1.6, a=clamp(u * 3), thick=7) as c:
            c.save(); c.clipRect(skia.Rect(-200, -240, 200, 180)); c.drawRect(skia.Rect(-200, -240, 200, 180), skia.Paint(Color=rgba((233, 237, 240))))
            for i in range(12): f.fill([(-220 + i * 40, 116), (-200 + i * 40, 116), (-236 + i * 46, 182), (-262 + i * 46, 182)], (120, 126, 134), .5)
            f.ink(P_line(-200, 116, 200, 116), INK, 5, wob=.3)
            if pair == 0:
                lp = (f.t - cards - .5) % 1.9; v = lp / 1.35; hopper(f, topple(clamp(v), 1 if s < 0 else -1), -120 if s < 0 else 62, 104, .74, ss(1.9, 1.74, lp) * (ss(0, .16, lp) if f.t > cards + 1 else 1))      # fades as the clip replays
            else:                                                 # quick-fire pairs, getting better as the answers add up
                r = _rnd01(pair, s); good = clamp(count / 900) * .8 + .3 * r; v = .24 + .52 * (.3 + .5 * r); P = backflip(v, 170, -30, .35 + .65 * clamp(good)); hopper(f, P, 20, 104, .56)
            c.restore(); f.ink(P_rect(-200, -240, 200, 180), INK, 4, wob=.5, seed=s + 5)
            win = 1 if pair == 0 else (1 if _rnd01(pair, 9) > .45 else -1); tk = f.p(choose, .35) if pair == 0 else 1.0
            f.ink(P_rect(-28, 192, 28, 246), SOFT, 4, wob=.4, seed=s + 8)
            if win == s: check(f, 2, 214, 26, tk, 12)
    if pair == 0 and f.t > choose:
        with f.sheet(cam, 30): f.pulse(cx, 180, choose + .1, 40, 420, 1.1, ORANGE, 16)
    if f.t > sim - .1:
        with f.sheet(cam):
            f.ink(P_line(-520, GY, 460, GY), INK, 6, f.p(sim - .1, .5), wob=.7)
            for i in range(24): f.ink(P_line(-500 + i * 40, GY + 8, -524 + i * 40, GY + 34), SOFT, 3, f.p(sim + i * .012, .25), wob=.2, seed=i)
            u = (f.t - go) / T; idle = .10 + .06 * math.sin(f.t * 5); x0 = 70; k = 1.42
            for g in (.33, .42, .50, .58, .68):                   # the frames it has just passed through
                if g < u - .02: hopper(f, backflip(g, 330, -110), x0, GY - 14, k, .42 * clamp((u - g) * 9) * (1 - .6 * ss(1, 1.6, u)), True)
            if u < 0: hopper(f, hopper_pose(0, idle, 0), x0, GY - 14, k, clamp((f.t - sim + .1) * 6))
            else: hopper(f, backflip(clamp(u), 330, -110) if u < 1 else hopper_pose(0, .06 + .05 * math.sin((f.t - go - T) * 5), 0) + [-110, 0], x0, GY - 14, k)
            f.pulse(x0 - 156, GY, go + T * .77, 60, 800, 1.5, ORANGE)
    f.dof(330, 1400, 6, 5)
    if f.t > n0 - .1:
        a = 1 - ss(go + .1, go + .4, f.t); f.text(f"{int(round(count))}", 530, 300, 140, ORANGE, "it", "r", a=a, p=f.p(n0 - .1, .2), halo=.9); f.text("answers", 560, 300, 80, ORANGE, "it", "l", a=a, p=f.p(n0 - .1, .4), halo=.9)


def _rnd01(a, b): return float(np.random.default_rng((a * 7919 + (b + 3) * 104729) % 2 ** 31).random())


# ------------------------------------------------------------------ the reward model
@shot
def a4_rm(f):
    second = f.cue("second"); num = f.cue("number,"); hi = f.cue("scores") - .1; name = f.at(2) - .15; sq = f.cue("squeezed")
    cam = f.cam((0, Cam(0, -420, 1.3, tilt=18, roll=-3)), (second, Cam(0, -300, 1.12, tilt=14, roll=-1.5)), (hi, Cam(0, -110, 1.02, tilt=10, roll=.5)), (name, Cam(0, -90, 1.0, tilt=9, roll=1)), (f.dur, Cam(0, -90, 1.06, tilt=5, roll=-1)))
    L = [(-1, [-270, -90, 90, 270]), (0, [-330, -165, 0, 165, 330]), (1, [-180, 0, 180])]; LY = {-1: -270, 0: -165, 1: -60}; out = (0, 26); gone = ss(name - .5, name + .1, f.t); rain = ss(name - .3, name + .2, f.t)
    glow = max(math.exp(-((f.t - num - .1) / .35) ** 2), math.exp(-((f.t - hi) / .35) ** 2), .75 * rain)
    with f.sheet(cam):
        prev = None
        for li, xs in L:
            g = f.p(second - .2 + .16 * (li + 1), .6)
            for i, x in enumerate(xs):
                if prev:
                    for j, x0 in enumerate(prev[1]): f.ink(P_line(x0, LY[prev[0]], x, LY[li], 6), mixc((160, 166, 178), ORANGE, .7 * glow), 2.6 + 1.5 * glow, g, .75, wob=.3, seed=i * 7 + j)
                elif g > 0: f.ink(P_line(-230 if x < 0 else 230, -385, x, LY[li], 6), (160, 166, 178), 2.6, g, .6 * (1 - gone), wob=.3, seed=i)
            prev = (li, xs)
        for x0 in L[-1][1]: f.ink(P_line(x0, LY[1], *out, 6), mixc((160, 166, 178), ORANGE, .7 * glow), 2.6 + 1.5 * glow, f.p(second + .3, .5), .75, wob=.3, seed=int(x0) + 400)
        for li, xs in L:
            for i, x in enumerate(xs): f.dot(x, LY[li], 17 * f.p(second - .1 + .16 * (li + 1), .4, overshoot), mixc((90, 96, 110), ORANGE, .25 + .75 * glow))
        f.dot(*out, 21 * f.p(second + .5, .4, overshoot), ORANGE)
    for s, nm, seed in ((-1, "A", 3), (1, "B", 8)):
        if gone >= 1: continue
        with f.card(cam, s * (230 + 260 * gone), -525 - 60 * gone, 350, 270, 10, s * (-2.0 + 8 * gone), a=f.p(-.2, .4) * (1 - gone)) as c, f.fade(1 - gone):
            f.text(nm, -138, -60, 74, INK, "it", "l"); lines(f, -60, -88, 190, 3, 32, seed=seed); lines(f, -136, 10, 270, 3, 32, seed=seed + 1)
            if s < 0: check(f, 118, 88, 30, f.p(.35, .4), 13)
    ax, x0, x1 = 165, -400, 400; pos = {"A": 235, "B": -165}
    with f.sheet(cam):
        f.ink(P_line(x0, ax, x1, ax), INK, 5, f.p(num - .5, .7), wob=.6)
        for i in range(9): f.ink(P_line(x0 + i * 100, ax - 11, x0 + i * 100, ax + 11), INK, 3.4, f.p(num - .4 + i * .04, .25), wob=.2, seed=i)
        f.text("low", x0, ax + 62, 42, GREY, "it", "l", p=f.p(num - .2, .5)); f.text("high", x1, ax + 62, 42, GREY, "it", "r", p=f.p(num - .1, .5))
        f.pulse(pos["A"], ax, hi + .5, 40, 480, 1.2, ORANGE, 16)
    for nm, t0 in (("B", num), ("A", hi)):                         # each answer drops out of the network onto the line
        u = (f.t - t0) / .55
        if u <= 0: continue
        e = ease_io(u); x, y = lerp(0, pos[nm], e), lerp(26, ax - 6, ease_in(clamp(u), 2)); f.ball(cam, x, y, 34 + 40 * math.sin(math.pi * clamp(u)), 40, ORANGE if nm == "A" else mixc(ORANGE, (200, 196, 190), .55), shadow=.3)
        px, py, sc = cam.pt(x, y, 74 if u > 1 else 60); f.text(nm, px, py + 19 * sc, 46 * sc, WHITE, "itb")
        with f.sheet(cam): f.text({"A": "2.1", "B": "–0.7"}[nm], pos[nm], ax - 96, 54, ORANGE if nm == "A" else SOFT, "it", p=f.p(t0 + .5, .35))
    if rain > 0:                                                  # thousands of choices, pressed through the network
        with f.sheet(cam):
            for k in range(54):
                v = ((f.t - name) * .5 + k / 54) - .15 * (k % 3) - .2; v = v % 1 if v > 0 else -1
                if v < 0: continue
                a = _rnd01(k, 1) * 2 - 1; y = lerp(-560, 26, v); w = lerp(470, 0, ss(.12, 1, v)); check(f, a * w, y, lerp(24, 6, v), min(1, v * 12), lerp(8, 3, v), mixc(BLUE, ORANGE, ss(.35, .7, v)))
    f.dof(320, 1400, 6, 5)
    f.text("a reward model", W / 2, 348, 104, ORANGE, p=f.p(name + .05, .6), halo=.9)
    f.math(r"P(A\succ B)\;=\;\sigma(\class{a}{r_A}-\class{b}{r_B})", W / 2, 1378, 54, INK, p=f.p(f.at(3) - .1, 1.1, clamp), cols={"a": ORANGE, "b": ORANGE})


# ------------------------------------------------------------------ InstructGPT
@shot
def a4_instruct(f):
    b1, b2, b3, b4, b5, b6 = (f.at(i) for i in range(1, 7)); SY, CY = 2140, 3600; ch = f.cue("ChatGPT.")
    px, py = f.page_xy("instructgpt", 850, 330, w=1000, y=-1300)
    cam = f.cam((0, Cam(px, py + 370, 1.0, tilt=30, roll=-5)), (b1 - .55, Cam(px, py + 330, 1.16, tilt=16, roll=-2)), (b1 + .15, Cam(0, -420, 1.12, tilt=12, roll=-1.5)), (b2 - .35, Cam(0, -420, 1.15, tilt=11, roll=-.5)), (b2 + .3, Cam(0, -270, 1.06, tilt=10, roll=.5)), (b3 - .35, Cam(0, -270, 1.08, tilt=9, roll=1)), (b3 + .3, Cam(0, 40, 1.02, tilt=8, roll=.5)), (b4 - .45, Cam(0, 40, 1.04, tilt=7, roll=1.5)), (b4 + .35, Cam(0, SY - 20, .98, roll=-1)), (b5 - .1, Cam(0, SY - 15, 1.03, roll=1)), (b5 + 1.0, Cam(0, CY - 90, 1.0, roll=1)), (f.dur, Cam(0, CY - 90, 1.13, roll=-1)))
    lv = f.p(b1 - .5, .65, ease_in)
    if lv < 1: f.page(cam, "instructgpt", 0, -1300 - 2400 * lv, 1000, hl={"title": f.on("OpenAI", 1.6)}); hush(f, 1 - ss(b1 - .6, b1 - .2, f.t))
    if b1 - .6 < f.t < b4 + .5:
        for i, (nm, t0) in enumerate((("copy", b1), ("rank", b2), ("chase", b3))):
            u = f.p(t0 - .3, .6); y = -545 + i * 370
            if u <= 0: continue
            with f.card(cam, 60 * (1 - u) * (-1) ** i, y + 260 * (1 - u), 900, 336, 70 * (1 - u), (-1.2, .9, -.7)[i], a=clamp(u * 3)):
                f.text(str(i + 1), -410, -86, 80, ORANGE, "it", "l"); f.text(nm, -362, -88, 62, INK, "it", "l", p=f.p(t0, .4))
                if i == 0:
                    f.typed("How do I cheer up a friend?", -150, -98, 35, INK, (f.t - t0) * 60); a, b = "Take them for a walk.", "Listen more than you talk."; w0, m0 = f.cue("write", 1), f.cue("copies", 1) - .3
                    f.text(a, -150, -36, 46, INK, "it", "l", p=f.p(w0, .7)); f.text(b, -150, 18, 46, INK, "it", "l", p=f.p(w0 + .45, .8)); f.text("a person", -410, -8, 36, GREY, "it", "l", p=f.p(w0, .5))
                    f.text("the model", -410, 104, 36, BLUE, "it", "l", p=f.p(m0, .5)); f.text(a, -150, 86, 46, BLUE, "it", "l", p=f.p(m0, .7)); f.text(b, -150, 138, 46, BLUE, "it", "l", p=f.p(m0 + .4, .8))
                elif i == 1:
                    rk, jd = f.cue("rank", 2), f.cue("reward", 2); frm, to = [2, 0, 3, 1], [1, 3, 0, 2]
                    for j, l in enumerate("ABCD"):
                        e = ease_io((f.t - rk - j * .09) / .7); x = lerp(-122 + frm[j] * 165, -122 + to[j] * 165, e); lift = -34 * math.sin(math.pi * e); best = 1 - to[j] / 3
                        f.c.drawRect(skia.Rect.MakeXYWH(x - 74, -62 + lift + 5, 138, 118), skia.Paint(AntiAlias=True, Color=rgba((0, 0, 10), .16))); f.c.drawRect(skia.Rect.MakeXYWH(x - 78, -66 + lift, 138, 118), skia.Paint(AntiAlias=True, Color=rgba((255, 255, 253))))
                        f.ink(P_rect(x - 78, -66 + lift, x + 60, 52 + lift, 8), mixc(INK, SOFT, .4), 3, wob=.3, seed=j); f.text(l, x - 62, -12 + lift, 52, INK, "it", "l"); lines(f, x - 14, -34 + lift, 60, 3, 20, width=5, seed=j + 3); lines(f, x - 60, 26 + lift, 104, 1, 20, width=5, seed=j + 9)
                        g = f.p(jd + j * .06, .5); f.c.drawRect(skia.Rect.MakeXYWH(x - 78, 128 - (18 + 46 * best) * g, 138, (18 + 46 * best) * g), skia.Paint(AntiAlias=True, Color=rgba(ORANGE, .3 + .7 * best)))
                    f.text("best", -200, -90, 34, ORANGE, "it", "l", p=f.p(rk + .8, .4)); f.text("worst", 432, -90, 34, GREY, "it", "r", p=f.p(rk + .8, .4)); f.text("its taste", -410, 124, 36, ORANGE, "it", "l", p=f.p(jd, .5))
                else:
                    c0 = f.cue("chases") - .5; X = lambda v: -190 + 590 * v; Y = lambda v: 108 - 190 * (1 - np.exp(-2.6 * v)) * 1.05
                    f.ink(P_line(-200, 120, 420, 120), INK, 4, f.p(t0, .5), wob=.5); f.ink(P_line(-200, 120, -200, -110), INK, 4, f.p(t0, .5), wob=.5); f.text("score", -176, -92, 42, ORANGE, "it", "l", p=f.p(t0 + .2, .4)); f.text("tries", 420, 158, 34, GREY, "it", "r", p=f.p(t0 + .2, .4))
                    v = clamp((f.t - c0) / 2.0); v = (math.floor(v * 7) + ease_io((v * 7) % 1)) / 7 if v < 1 else 1; P = np.c_[X(np.linspace(0, 1, 60)), Y(np.linspace(0, 1, 60))]
                    f.ink(P, ORANGE, 7, v, wob=.5); q = along(P, v); f.dot(q[0], q[1], 21 * f.p(t0 + .1, .3), BLUE); f.ring(q[0], q[1], 34, BLUE, 5, .3, 3)
    if b4 - .5 < f.t < b5 + 1.1:                                   # the small ball outweighs the big one, volumes to scale
        tip = f.cue("preferred", 4) - .05; a = lerp(-9.5, 9.5, overshoot((f.t - tip) / .75, 2.2)) if f.t > tip else -9.5 + .6 * math.sin(f.t * 2); r = math.radians(a); d, n = np.array([math.cos(r), math.sin(r)]), np.array([math.sin(r), -math.cos(r)]); O = np.array([0, SY + 190]); R, rr = 236, 236 / (175 / 1.3) ** (1 / 3)
        with f.sheet(cam):
            g = f.p(b4 - .4, .5); f.fill([O + [-70, 150], O + [70, 150], O + [0, 6]], INK, .1 * g); f.ink(P_poly([O + [-70, 150], O + [70, 150], O + [0, 6]], 10, True), INK, 6, g, wob=.6); f.ink(P_line(-330, SY + 341, 330, SY + 341), INK, 5, g, wob=.7)
            pl = [O - 420 * d - 9 * n, O + 420 * d - 9 * n, O + 420 * d + 9 * n, O - 420 * d + 9 * n]; f.fill(pl, WOOD, g); f.ink(P_poly(pl, 10, True), INK, 3, g, wob=.5)
            f.pulse(*(O + 330 * d), tip + .5, 50, 700, 1.4, ORANGE)
        big = O - 185 * d + (R + 9) * n; sm = O + 340 * d + (rr + 9) * n; fall = f.p(b4 - .35, .55)
        f.ball(cam, big[0], big[1] - 700 * (1 - fall), 0, R, (150, 156, 168), shadow=0); f.ball(cam, sm[0], sm[1] - 700 * (1 - f.p(b4 - .1, .55)), 0, rr, BLUE, shadow=0)
        with f.sheet(cam):
            f.text("175 billion", big[0], big[1] + 6, 74, WHITE, "it", p=f.p(b4 + .4, .5)); f.text("GPT-3", big[0], big[1] + 66, 46, WHITE, "it", p=f.p(b4 + .5, .5)); f.text("1.3 billion", sm[0] - 26, sm[1] - 118, 66, BLUE, "it", p=f.p(b4 + .3, .5)); f.text("InstructGPT", sm[0] - 26, sm[1] - 70, 42, BLUE, "it", p=f.p(b4 + .4, .5))
    if f.t > b5 - .1:                                              # its sibling rolls out into the world
        u = clamp((f.t - b5) / 1.05); P = P_curve([(330, SY + 160), (440, SY + 420), (-120, SY + 700), (-318, CY - 40)], 20); q = along(P, ease_io(u)); y = q[1]
        w = lerp(0, 860, f.p(b5 + .85, .55)); bx = CY - 40
        if w > 2:
            with f.sheet(cam):
                rr2 = skia.Rect(-430, bx - 86, -430 + w, bx + 86); sh = skia.Paint(AntiAlias=True, Color=rgba((10, 12, 20), .22)); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); f.c.drawRoundRect(rr2.makeOffset(8, 12), 80, 80, sh)
                f.c.drawRoundRect(rr2, 80, 80, skia.Paint(AntiAlias=True, Color=rgba((253, 253, 251)))); f.c.drawRoundRect(rr2, 80, 80, skia.Paint(AntiAlias=True, Color=rgba(INK), Style=skia.Paint.kStroke_Style, StrokeWidth=4.5))
        f.ball(cam, q[0], q[1], 0, 46, BLUE, shadow=0)
        with f.sheet(cam):
            if u >= 1:
                f.typed("Ask me anything", -230, bx + 18, 54, GREY, (f.t - b5 - 1.3) * 18, a=1, cursor=BLUE); f.pulse(-318, bx, ch, 50, 900, 1.6, BLUE)
            f.text("ChatGPT", 0, bx - 190, 190, BLUE, "it", p=f.p(ch - .05, .55)); f.text("30 November 2022", 0, bx + 170, 38, ORANGE, "cap", p=f.p(ch + .4, .6))
    f.dof(330, 1400, 5, 4)


# ------------------------------------------------------------------ PPO
@shot
def a4_ppo(f):
    b1, b2, b3 = f.at(1), f.at(2), f.at(3); big, fall, end = f.cue("big") - .05, f.cue("fall"), f.cue("cliff.") + .1; PY = 1750; fifth = f.cue("fifth,"); stop = f.cue("stops")
    A = Cam(-60, 0, .95, tilt=62, yaw=20, roll=-1, cy=110)
    cam = f.cam((0, A), (b1, replace(A, x=0, zoom=1.02, yaw=27)), (b2 - .35, replace(A, x=120, zoom=1.12, yaw=36)), (b2 + .45, Cam(0, PY - 60, 1.0, tilt=8, roll=-1.5)), (f.dur, Cam(0, PY - 70, 1.07, tilt=5, roll=1)))
    edge = lambda y: 190 + 34 * np.sin(y / 150) + 16 * np.sin(y / 61)

    def hgt(X, Y):
        rise = np.clip((X + 780) / 960, 0, 1); rise = rise * rise * (3 - 2 * rise); return 330 * rise * (1 - 1 / (1 + np.exp(np.clip(-(X - edge(Y)) / 15.0, -40, 40)))) * np.exp(-(Y / 620) ** 4) + 5 * np.sin(X / 70) * np.sin(Y / 83)
    if f.t < b2 + .35:
        f.terrain(cam, hgt, lambda X, Y, Z: (ORANGE[0], ORANGE[1], ORANGE[2], .50 * np.clip((Z - 120) / 210, 0, 1) ** 1.6), extent=(-1000, -760, 1000, 760), n=440, shade=.82, ao=.6, ao_r=12, grid=64, grid_a=.28, edge=.14, solid=.35)
        z = lambda x, y=40.: float(hgt(np.array(x), np.array(y)))
        hops = [-620, -520, -420, -320, -225, -130]; n = clamp((f.t - .25) / (big - .5)) * (len(hops) - 1); i = min(int(n), len(hops) - 2); e = ease_io((n - i)); x = lerp(hops[i], hops[i + 1], e); zz = z(x) + 26 * math.sin(math.pi * e); col = BLUE
        tr = np.linspace(-620, x, 40); f.ink3(cam, [(q, 40, z(q) + 6) for q in tr], BLUE, 6, 1, .75, wob=.4)
        for q in hops:
            if q <= x + 1: a, b, k = cam.pt(q, 40, z(q) + 6); f.dot(a, b, 11 * k, BLUE)
        if f.t > big:
            u = clamp((f.t - big) / (end - big)); xs = lambda v: -130 + 610 * v; h0 = z(-130) + 30; zs = lambda v: h0 + 700 * v - (h0 + 670) * v * v; x = xs(u); zz = zs(u) - 30; col = mixc(BLUE, RED, ss(.5, .75, u))
            f.ink3(cam, [(xs(v), 40, zs(v)) for v in np.linspace(0, u, 40)], RED, 6, 1, .8, wob=.4)
        f.ball(cam, x, 40, zz + 30, 30, col, shadow=.0)
        with f.sheet(cam): f.pulse(xs(1) if f.t > big else 0, 40, end, 40, 620, 1.2, RED)
        if f.t < big: q = cam.pt(x, 40, zz + 34); f.text("a small step", q[0] - 20, q[1] - 74, 56, BLUE, p=f.on("gentle.", .5), a=1 - ss(big - .3, big, f.t), halo=.9)
        else: q = cam.pt(170, 40, 470); f.text("one big step", q[0] + 60, q[1] - 6, 62, RED, p=f.p(big + .1, .5), halo=.9)
    if f.t > b2 - .3:
        X = lambda r: (r - 1) * 980; base = PY + 175; Y = lambda v: base - (v - .62) * 620; g = f.p(b2 + .2, .7)
        with f.sheet(cam):
            f.math(r"\class{r}{r}\;=\;\frac{\text{\class{n}{new odds}}}{\text{\class{o}{old odds}}}", 0, PY - 462, 66, INK, p=f.p(f.cue("compares") - .1, 1.0, clamp), cols={"r": BLUE, "n": BLUE, "o": SOFT}, a=1)
            f.ink(P_line(X(.58), base, X(1.42), base), INK, 5, g, wob=.6)
            for r, nm in ((.8, "0.8"), (1, "1"), (1.2, "1.2")):
                k = f.p(b2 + .6 + abs(r - 1), .4); lim = r != 1; f.ink(P_line(X(r), base - (50 if lim else 16), X(r), base + 22), RED if lim else INK, 10 if lim else 4, k, wob=.3); f.math(nm, X(r), base + 76, 48, RED if lim else INK, p=k)
            goes = ease_io((f.t - f.cue("moved") + .1) / max(.3, fifth - f.cue("moved") + .15)); r = 1 + .055 * math.sin((f.t - b2) * 2.2) * (1 - ss(b3 - .3, b3, f.t)) + .2 * goes; r -= .02 * abs(math.sin((f.t - fifth) * 16)) * math.exp(-max(0, f.t - fifth) * 6) * (f.t > fifth)
            c = P_poly([(X(.62), Y(.62)), (X(1.2), Y(1.2)), (X(1.42), Y(1.2))], 30); f.ink(P_line(X(1.2), Y(1.2), X(1.31), Y(1.31)), PALE, 5, f.p(b3 + .1, .8), 1, wob=.4, dash=(16, 14)); f.ink(c, ORANGE, 8, f.p(b3 - .1, 1.0, smooth), wob=.4)
            f.math(r"\min\bigl(\,\class{r}{r}\,\class{a}{A},\;\;\mathrm{clip}(\class{r}{r},\,\class{l}{0.8},\,\class{l}{1.2})\,\class{a}{A}\,\bigr)", 0, PY - 300, 60, INK, p=f.p(b3 - .1, 1.0, clamp), cols={"r": BLUE, "a": ORANGE, "l": RED})
            f.text("what it gains", X(.86), Y(.99), 48, ORANGE, "it", "r", p=f.p(b3 + .2, .5)); f.text("by moving", X(.86), Y(.99) + 48, 48, ORANGE, "it", "r", p=f.p(b3 + .3, .5)); f.text("nothing", X(1.225), Y(1.2) + 62, 48, BLUE, "it", "l", p=f.p(stop - .1, .4)); f.text("more", X(1.225), Y(1.2) + 110, 48, BLUE, "it", "l", p=f.p(stop, .4))
            f.ink(P_line(X(r), base - 24, X(r), Y(min(r, 1.2)) + 14), BLUE, 3, f.p(b3 + .3, .5), .6, dash=(10, 9), wob=.2); f.dot(X(r), Y(min(r, 1.2)), 17 * f.p(b3 + .3, .3), ORANGE)
            f.arrow(X(r) + 34, base - 26, X(r) + 34 + 110 * f.p(b3, .4), base - 26, ORANGE, 8, f.p(b3, .4), 24, a=1 - ss(stop - .1, stop + .25, f.t)) if r < 1.195 or f.t < stop + .3 else None
            f.pulse(X(1.2), base - 24, fifth + .05, 30, 520, 1.2, BLUE)
        f.ball(cam, X(r), base - 24, 0, 30, BLUE, shadow=0)
    f.dof(330, 1410, 6, 5)
    f.text("PPO", W / 2, 330, 150, BLUE, p=f.on("PPO", .5), halo=.8); f.text("Proximal Policy Optimization, 2017", W / 2, 386, 34, ORANGE, "cap", p=f.p(f.cue("PPO") + .2, .7), halo=.8)


# ------------------------------------------------------------------ the leash
@shot
def a4_leash(f):
    st, pay = f.cue("further") - .1, f.cue("pays.") - .1
    cam = f.cam((0, Cam(-20, 0, 1.02, tilt=58, yaw=-10, roll=-1.5, cy=70)), (f.dur, Cam(50, 0, 1.08, tilt=55, yaw=8, roll=1.5, cy=90)))
    pull = ss(st, pay, f.t); snap = f.t - pay - .25; x = -190 + 190 * ss(-.3, .7, f.t) + 320 * pull - (150 * (1 - math.exp(-snap * 5) * math.cos(snap * 11)) if snap > 0 else 0); y0 = 20; tug = clamp((x - 0) / 320)
    g = lambda X, Y, m, s: np.exp(-((X - m) ** 2 + (Y - y0) ** 2) / (2 * s * s))
    S1 = 76; wt = lambda X, Y: 1 / (1 + np.exp(np.clip(((X - x) ** 2 - (X + 190) ** 2) / (2 * S1 * S1) * .9, -40, 40)))

    def tint(X, Y, Z):
        w = wt(X, Y) if x > -186 else 0 * X; a = np.clip(Z / 170, 0, 1) * .95; o = (150, 154, 163); return tuple(o[i] + (BLUE[i] - o[i]) * w for i in range(3)) + (a,)
    f.terrain(cam, lambda X, Y: 300 * (g(X, Y, -190, S1) ** 3 + g(X, Y, x, S1) ** 3) ** (1 / 3), tint, extent=(-820, -640, 900, 640), n=320, shade=.62, ao=.45, light=(-.55, .10, .80), grid=64, grid_a=.26, edge=.14, solid=.3)
    a, b = np.array([-190, y0, 318.]), np.array([x, y0, 318.]); d = abs(x + 190); sag = 26 + 80 * (1 - tug) ** 1.3; col = mixc(INK, RED, ss(.35, .95, tug)); buzz = 7 * tug * math.sin(f.t * 46) * ss(pay - .8, pay, f.t) * math.exp(-max(0, snap) * 3)
    v = np.linspace(0, 1, 46); f.ink3(cam, np.c_[a[0] + (b[0] - a[0]) * v, np.full(46, y0), 318 + 12 - (sag - 26) * 4 * v * (1 - v) + buzz * np.sin(v * math.pi * 3)], col, 9 - 4 * tug, f.p(.15, .7), 1, wob=.3)
    for p in (a, b): q = cam.pt(p[0], p[1], 326); f.dot(q[0], q[1], 13 * q[2] * f.p(.1, .3), col)
    f.dof(420, 1400, 6, 6)
    qa, qb = cam.pt(-190, y0, 330), cam.pt(x, y0, 330)
    f.text("the old model", max(230, qa[0] - 60), qa[1] - 100, 56, SOFT, p=f.p(.3, .5), halo=.9)
    f.text("the new one", min(870, qb[0] + 150 * (1 - tug) + 10), qb[1] - 66, 56, BLUE, p=f.p(.7, .5), halo=.9)
    k = 1 + .55 * tug
    f.math(r"\text{reward}", 552, 440, 88, ORANGE, p=f.p(f.cue("leash") - .1, .6, clamp), align="r"); f.math(r"-", 598, 440, 88, INK, p=f.p(st, .3))
    f.math(r"\beta\,\mathrm{KL}", 640, 440 + 14 * (k - 1), 74 * k, RED, p=f.p(st, .6, clamp), align="l"); f.text("distance from the old one", 790, 524, 40, RED, p=f.p(st + .5, .7))
    f.pulse(590 + 80 * k, 420, pay + .1, 60, 520, 1.2, RED, 16)


# ------------------------------------------------------------------ the boat
COURSE = P_curve([(240, 2300), (300, 1500), (335, 1150), (330, 900), (322, 640), (250, 400), (262, 150), (330, -130), (250, -420), (20, -590), (-210, -740), (-250, -960), (-250, -1180), (-330, -1500), (-420, -1900), (-380, -2500)], 24)
RACE = COURSE[(COURSE[:, 1] < 820) & (COURSE[:, 1] > -1130)]
LAG, LR, HW = np.array([-150., 210.]), 160, 92


@lru_cache(None)
def coast():
    """Shorelines of river + lagoon: the coast itself and two echo lines in the water, like an old chart."""
    out = []
    for inset in (0, 16, 34):
        pt = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2 * (HW - inset), StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kButt_Cap); river = skia.Path(); pt.getFillPath(skpath(COURSE), river)
        a = np.linspace(0, 2 * math.pi, 90, endpoint=False); r = 292 + 22 * np.sin(a * 3 + 1) + 14 * np.sin(a * 5) - inset; lag = skpath(np.c_[LAG[0] + r * np.cos(a), LAG[1] + r * .95 * np.sin(a)], True)
        u = skia.Op(skia.Op(river, river, skia.PathOp.kUnion_PathOp), lag, skia.PathOp.kUnion_PathOp); m = skia.PathMeasure(u, False); best = np.zeros((1, 2)); blen = 0
        while True:
            L = m.getLength()
            if L > blen: blen = L; best = np.array([[p.x(), p.y()] for p in (m.getPosTan(d)[0] for d in np.linspace(0, L, 780))])
            if not m.nextContour(): break
        out.append(best)
    return out


@lru_cache(None)
def approach():
    """Up the river, then a change of heart: off into the lagoon, joining the circle (clockwise on screen) near its foot."""
    a = np.radians(60); j = LAG + LR * np.array([math.cos(a), math.sin(a)]); return P_curve([(330, 880), (322, 640), (262, 440), (200, 322), (110, 290), (15, 305), tuple(j)], 24)[:-1]


def boat(f, x, y, ang, k=1.0, col=BLUE, a=1.0):
    """Seen from above, bow along ang."""
    c = f.c; c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(k, k)
    f.fill(P_curve([(-36, -17), (10, -20), (50, 0), (10, 20), (-36, 17), (-36, -17)], 8) + [5, 7], (30, 50, 80), .22 * a, 4)
    hull = P_curve([(-36, -17), (10, -20), (50, 0), (10, 20), (-36, 17)], 8); f.fill(hull, col, a); f.ink(np.r_[hull, hull[:1]], INK, 3.4, 1, a, wob=.3, seed=2)
    f.fill([(-24, -10), (6, -11), (6, 11), (-24, 10)], (250, 250, 246), a); f.ink(P_rect(-24, -10, 6, 10, 5), INK, 2.4, 1, a, wob=.2); f.ink(P_line(14, -8, 14, 8, 6), INK, 3, 1, a, wob=.1); c.restore()


def flame(f, x, y, h, seed, a=1.0):
    for k, (col, s) in enumerate(((RED, 1.0), ((240, 120, 30), .68), ((255, 214, 90), .38))):
        w = h * .36 * s; hh = h * s * (1 + .28 * float(noise1(f.t * 9 + seed * 3.7 + k, seed))); lean = h * .22 * float(noise1(f.t * 6 + seed, seed + 9))
        f.fill(P_curve([(x - w * .5, y), (x - w, y - hh * .32), (x - w * .3 + lean * .4, y - hh * .62), (x + lean, y - hh), (x + w * .45 + lean * .3, y - hh * .55), (x + w, y - hh * .3), (x + w * .5, y), (x - w * .5, y)], 6), col, a)


def duck(f, x, y, k=1.0):
    c = f.c; c.save(); c.translate(x, y + 3 * math.sin(f.t * 3)); c.rotate(4 * math.sin(f.t * 2.3)); c.scale(k, k)
    for r in (0, 1): f.ink(P_arc(0, 18, 58 + 22 * r + 8 * ((f.t * .7) % 1), 20, 160, 20, ry=16), (140, 160, 182), 3, 1, .8 - .3 * r, wob=.4, seed=r)
    body = P_curve([(-46, -8), (-58, -30), (-30, -18), (4, -18), (14, -34), (12, -54), (30, -66), (48, -54), (44, -36), (40, -8), (16, 14), (-26, 14), (-46, -8)], 7)
    f.fill(body, (252, 226, 120)); f.ink(body, INK, 4, wob=.4, seed=5); f.fill([(46, -54), (68, -47), (46, -41)], RED); f.ink(P_poly([(46, -54), (68, -47), (46, -41)], 5), INK, 3, wob=.2); f.dot(34, -54, 3.6, INK); f.ink(P_curve([(-22, -6), (-4, 4), (12, -6)], 6), INK, 3, wob=.3); c.restore()


@shot
def a4_boat(f):
    b1, b2, b3, b4, b5 = (f.at(i) for i in range(1, 6)); ts, tj = f.cue("trains") - .1, b2 + .35; crash = f.cue("crashing"); fire = f.cue("fire,") - .15; fin = f.cue("finishing") - .45; back = b5 - .5; mean = f.cue("Not")
    AP = approach(); La = arclen(AP)[-1]; om = 2 * math.pi / 1.75; v = om * LR; pw = max(1.0, v * (tj - ts) / La); a0 = math.radians(60); wob = ss(fire, fire + .3, f.t)

    def where(t):
        """Boat position, heading and laps done at second t."""
        if t < tj:
            u = clamp((t - ts) / (tj - ts)) ** pw; p, q = along(AP, u), along(AP, min(1, u + .01)); p0 = along(AP, u - .01); return p, math.atan2(*(q - p0)[::-1]), 0.0
        th = om * (t - tj); a = a0 + th; j = ss(fire, fire + .3, t); r = LR + 9 * j * math.sin(t * 7.3); return LAG + r * np.array([math.cos(a), math.sin(a)]), a + math.pi / 2 + .22 * j * math.sin(t * 9.1), th
    p, ang, th = where(f.t); tg = [math.radians(d) for d in (70, 190, 310)]; hits = lambda t: sum(int(max(0, (om * (t - tj) - (a - a0) % (2 * math.pi)) // (2 * math.pi) + 1)) if t > tj else 0 for a in tg); n = hits(f.t)
    F = Cam(-190, -930, 1.5, tilt=14, roll=2, cy=-110); LC = Cam(LAG[0] + 30, LAG[1], 1.42, tilt=18, roll=-1, cy=-110)
    cam = f.cam((0, Cam(20, 60, .66, tilt=30, roll=-6, yaw=-6, cy=-110)), (ts - .3, Cam(150, 420, 1.0, tilt=24, roll=-3, cy=-90)), (b2 - .3, Cam(110, 330, 1.22, tilt=20, roll=-1, cy=-70)), (b2 + .8, LC), (b3, replace(LC, zoom=1.52, roll=1)), (fire + .4, replace(LC, zoom=1.72, roll=2, tilt=14)), (fin, replace(LC, zoom=1.62, roll=1)), (fin + .75, F), (back, replace(F, zoom=1.52)), (back + .8, Cam(-20, 5, .62, tilt=12, roll=-1, cy=-90)), (f.dur, Cam(-20, 5, .655, tilt=9, roll=1, cy=-90)))
    sh, e1, e2 = coast(); g = f.p(-.9, 1.7, smooth); close = skpath(sh, True); pp = skia.Paint(AntiAlias=True, Color=rgba(WATER, .95 * ss(-.5, .45, f.t)))
    with f.sheet(cam):
        f.c.drawPath(close, pp); f.ink(np.r_[sh, sh[:1]], INK, 7, g, wob=1.6); f.ink(np.r_[e1, e1[:1]], (120, 146, 172), 3, g, .8, wob=1.2); f.ink(np.r_[e2, e2[:1]], (150, 174, 196), 2.4, g, .6, wob=1.2)
        for i in range(34):                                        # ripples
            q = along(RACE, _rnd01(i, 2)) + [(_rnd01(i, 3) - .5) * 90, 0] if i < 22 else LAG + 230 * math.sqrt(_rnd01(i, 4)) * up(_rnd01(i, 5) * 6.28); s = 13 + 8 * _rnd01(i, 6); dx = 5 * math.sin(f.t * 1.2 + i); f.ink(P_curve([(q[0] - s + dx, q[1]), (q[0] - s / 2 + dx, q[1] - 5), (q[0] + dx, q[1]), (q[0] + s / 2 + dx, q[1] - 5), (q[0] + s + dx, q[1])], 4), (126, 152, 178), 2.6, ss(.6, 1.2, f.t), .8, wob=.2, seed=i)
        for i, (x, y, s) in enumerate(((-400, 640, 1.2), (-280, 700, .9), (-60, 720, 1.1), (90, 700, .8), (-700, -420, 1.1), (-620, -560, .8), (-40, -330, 1.0), (460, -520, 1.1), (380, -700, .9), (240, -760, 1.2), (620, -900, .9), (-480, -660, 1.0), (560, -260, 1.2), (-760, 120, 1.0), (-680, 560, 1.2), (-500, 420, .9), (470, 330, .9), (490, 180, 1.1))):   # trees
            q = f.p(.5 + i * .05, .5)
            if q > 0: f.ink(P_line(x, y + 26 * s, x, y + 6 * s, 6), WOOD, 5 * s, q, wob=.2, seed=i); f.ink(P_poly([(x - 24 * s, y + 8 * s), (x, y - 46 * s), (x + 24 * s, y + 8 * s)], 6, True), (70, 96, 84), 4 * s, q, wob=.5, seed=i + 40)
        for y, x0, x1 in ((760, 330, HW - 6), (-960, -250, HW - 6)):   # start and finish lines
            for r in range(2):
                for i in range(12): f.fill([(x0 - x1 + i * x1 / 6, y + r * 15), (x0 - x1 + (i + 1) * x1 / 6, y + r * 15), (x0 - x1 + (i + 1) * x1 / 6, y + 15 + r * 15), (x0 - x1 + i * x1 / 6, y + 15 + r * 15)], INK if (i + r) % 2 else WHITE, .9 * ss(.6, 1.0, f.t))
        f.text("start", 330 + 120, 790, 52, INK, "it", "l", p=f.p(.7, .5), a=1 - ss(back, back + .4, f.t)); f.text("finish", -250 - 116, -934, 66, INK, "it", "r", p=f.p(.8, .5)); f.text("a lagoon", LAG[0], LAG[1] + 14, 46, (70, 96, 126), "it", p=f.p(b2 - .2, .6), a=1 - ss(crash - .3, crash, f.t))
        if f.t > mean - .4:                                        # what was meant, and what was paid for
            dash = RACE[(RACE[:, 1] < 730) & (RACE[:, 1] > -860)]; pq = f.p(mean - .35, 1.0, smooth); Ld = arclen(dash)[-1]
            for k in range(int(Ld / 62)):
                if (k + .5) * 62 / Ld < pq: stroke(f, trim(dash, k * 62 / Ld, (k * 62 + 34) / Ld), 11, INK)
            for sx in (-1, 1): stroke(f, P_line(-248 + sx * 44, -858, -248, -908), 11, INK, f.p(mean + .5, .3))
        # targets: hit, gone, and back again
        for k, a in enumerate(tg):
            q = LAG + LR * np.array([math.cos(a), math.sin(a)]); since = ((th - (a - a0) % (2 * math.pi)) % (2 * math.pi)) / om if n > 0 and th >= (a - a0) % (2 * math.pi) else 9; s = f.p(b2 - .5 + k * .16, .4, overshoot) if since > 8 else overshoot(clamp((since - .75) / .35))
            if s > 0: f.ring(q[0], q[1], 40 * s, ORANGE, 7, .9, .8); f.dot(q[0], q[1], 24 * s, ORANGE); f.dot(q[0], q[1], 9 * s, WHITE)
            if since < .7: e = ease_out(since / .7); f.ring(q[0], q[1], 30 + 60 * e, ORANGE, 9 * (1 - e) + 1, .7 * (1 - e), 3); f.text("+1", q[0] + 30 * math.cos(a), q[1] - 20 - 70 * e, 60, ORANGE, "itb", a=1 - e ** 3)
        # somebody else's boat, minding its own business in the lagoon
        ca = a0 + om * (crash + .1 - tj); ck = (f.t - crash - .1); per = 2 * math.pi / om; last = ck % per if ck > 0 else 9; cb = LAG + (LR + 62) * np.array([math.cos(ca), math.sin(ca)]); jolt = 16 * math.exp(-last * 5) * math.cos(last * 26) if ck > 0 else 0
        for i, (off, delay) in enumerate(((-40, .0), (38, .16))):  # two rivals who go the right way
            u = clamp((f.t - ts - .1 - delay) / 6.4); q0 = along(RACE, .05 + .94 * u ** 1.25); q1 = along(RACE, min(1, .06 + .94 * u ** 1.25)); h = math.atan2(*(q1 - q0)[::-1]); nn = np.array([-math.sin(h), math.cos(h)])
            if u < .985: boat(f, *(q0 + nn * off), h, .82, (176, 180, 188), f.p(.9, .4))
        if f.t < back + 9: boat(f, cb[0] + jolt * .5, cb[1] + jolt * .3, ca + 1.2 + jolt * .03 + .25 * (ck > 0), .9, (214, 208, 196), f.p(b2, .4))
        if 0 < last < .45:
            c2 = cb * .55 + (LAG + LR * np.array([math.cos(ca), math.sin(ca)])) * .45
            for k in range(9): d = up(k * .698 + .2); r0, r1 = 26 + 80 * last / .45, 60 + 120 * last / .45; f.ink(P_line(*(c2 + d * r0), *(c2 + d * r1), 6), RED, 7, 1, 1 - last / .45, wob=.3, seed=k)
        # wake
        if f.t > ts:
            W0 = [where(f.t - k * .035) for k in range(20)]
            for s in (-1, 1):
                ww = np.array([q - 34 * np.array([math.cos(h), math.sin(h)]) + s * (9 + 2.4 * k) * np.array([-math.sin(h), math.cos(h)]) for k, (q, h, _) in enumerate(W0)]); f.ink(ww, (250, 252, 254), 6, 1, .95, wob=.3)
        # smoke, left behind where the boat was
        for k in range(26):
            tk = math.floor(f.t / .09) * .09 - k * .09; age = f.t - tk
            if tk > fire: q, _, _ = where(tk); rr = 13 + 26 * age; m = skia.Paint(AntiAlias=True, Color=rgba((74, 78, 90), .50 * (1 - age / 2.4))); m.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3 + 7 * age)); f.c.drawCircle(q[0] + 30 * float(noise1(tk * 7, 3)) + 26 * age, q[1] - 26 - 66 * age, rr, m)
        boat(f, *p, ang, 1.15, BLUE, f.p(.9, .4))
        if wob > 0:
            for k, (o, s) in enumerate(((-26, 58), (-8, 44), (14, 34))): flame(f, p[0] + o * math.cos(ang), p[1] + o * math.sin(ang) + 8, s * wob * 1.35, k + 1)
        if fin - .3 < f.t:
            dk = clamp((f.t - fin - .4) / max(1.0, .62 * (back - fin))); duck(f, -262 + 14 * dk, lerp(-838, -985, dk), 1.05); f.text("1st", -96, -978, 92, INK, "it", "l", p=f.p(fin + .4 + .50 * (back - fin), .35), a=1 - ss(back, back + .4, f.t))
        if f.t > back:
            f.text("what you rewarded", -330, -158, 90, ORANGE, "it", p=f.p(b5 + .1, .6)); f.text("what you meant", -110, -925, 90, INK, "it", "l", p=f.p(mean, .6))
    f.dof(300, 1410, 5, 5)
    # the score, and the mark it would reach by finishing
    s = f.p(b2 - .3, .5); hide = 1 - ss(back - .1, back + .3, f.t); y = 330
    if s > 0 and hide > 0:
        with f.fade(s * hide):
            m = skia.Paint(AntiAlias=True, Color=rgba((40, 44, 60), .22), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); f.c.drawRect(skia.Rect(90, 262, 996, 430), m); f.c.drawRect(skia.Rect(84, 250, 996, 424), skia.Paint(AntiAlias=True, Color=rgba((253, 253, 249))))
            bw = 620 * clamp(n / 34); f.text("score", 128, y - 28, 50, ORANGE, "it", "l"); f.text(str(n), 962, y + 40, 128, ORANGE, "it", "r")
            f.c.drawRoundRect(skia.Rect(128, y - 12, 748, y + 14), 13, 13, skia.Paint(AntiAlias=True, Color=rgba((255, 255, 253), .9))); f.c.drawRoundRect(skia.Rect(128, y - 12, 128 + max(bw, 13), y + 14), 13, 13, skia.Paint(AntiAlias=True, Color=rgba(ORANGE))); f.ink(P_rect(128, y - 12, 748, y + 14), INK, 3, wob=.4)
            m = f.p(b4 - .2, .4); f.ink(P_line(338, y - 26, 338, y + 32), INK, 6, m, wob=.3); f.text("finishing the race", 338, y + 72, 42, INK, "it", p=m)


# ------------------------------------------------------------------ the flipped sign
@shot
def a4_sign(f):
    k = "ziegler_signflip"; w = 1500; b1, b2, b3 = f.at(1), f.at(2), f.at(3); flip = f.cue("flips") + .05; asleep = f.cue("asleep."); filthy = f.cue("filthy"); wake = f.cue("wake") - .2; down = f.cue("pointing"); HX, HY = 2300, 500
    P = lambda a, b: f.page_xy(k, a, b, w=w); (x0, y0), (x1, y1), (x2, y2) = P(1180, 1610), P(1200, 1900), P(1180, 1830)
    cam = f.cam((0, Cam(x0, y0 - 40, 1.28, tilt=24, roll=-4)), (flip, Cam(x0, y0 - 20, 1.42, tilt=12, roll=-2)), (b1 - .2, Cam(x0, y0, 1.46, tilt=10, roll=-1)), (b1 + .8, Cam(x1 + 40, y1 - 10, 1.75, tilt=12, roll=2)), (b2 - .1, Cam(x1 + 60, y1, 1.86, tilt=10, roll=1)), (b2 + .7, Cam(x2, y2 - 90, 1.42, tilt=8, roll=-1)), (b3 - .35, Cam(x2, y2 - 90, 1.48, tilt=6, roll=1)), (b3 + .4, Cam(HX, HY, 1.0, tilt=4, roll=-1)), (f.dur, Cam(HX, HY + 10, 1.1, tilt=3, roll=1)))
    if f.t < b3 + .4:
        f.page(cam, k, 0, 0, w, hl={"bug": f.on("bug", 1.3, 0), "asleep": f.p(asleep - .35, .5), "bad": f.p(f.cue("fluent,") - .1, .9)}); hush(f)
        cx, cy = P(1180, 1395); u = f.p(.1, .6); go = ss(b1 - .3, b1 + .3, f.t)
        if go < 1:
          with f.card(cam, cx + 300 * go, cy - 300 * (1 - u) - 420 * go, 560, 230, 46 + 100 * (1 - u) + 200 * go, -2.5 + 14 * go, a=clamp(u * 3) * (1 - go) ** .5):
            v = f.p(flip, .3); gone = f.p(flip + .22, .25); stroke(f, P_line(-210, -50, -210, 50), 17, INK, 1 - gone); stroke(f, P_line(-260, 0, -160, 0), 17, INK); stroke(f, P_curve([(-262, 7), (-226, -3), (-190, 3), (-148, -5)], 10), 23, RED, 1, v)
            f.text("reward", 76, 34, 120, ORANGE, "it"); f.pulse(-210, 0, flip + .25, 50, 420, 1.1, RED, 16)
        c = f.p(wake + .35, .6) if f.t > wake else 0
        if c > 0:
            ox, oy = P(1180, 1560)
            with f.card(cam, ox, oy + 90 * (1 - c), 640, 350, 60, 1.6, (253, 252, 246), a=clamp(c * 3)):
                n = (f.t - wake - .6) * 26; s1, s2, s3 = "The bakery opens at six,", "and the baker", "with the"; f.typed(s1, -282, -98, 37, INK, n); f.typed(s2, -282, -34, 37, INK, n - 24); f.typed(s3, -282, 30, 37, INK, n - 40)
                for i, (a, b, y, t) in enumerate(((28, 240, -34, 0), (-120, 110, 30, .22), (126, 268, 30, .36), (-282, -60, 94, .5), (-44, 150, 94, .62))):
                    q = f.p(filthy - .55 + t, .16, clamp); q = q if n > 24 else 0
                    if q > 0: f.c.drawRect(skia.Rect(a, y - 32, a + (b - a) * q, y + 9), skia.Paint(AntiAlias=True, Color=rgba((16, 17, 20))))
    nn = ss(b1 - .1, b1 + .7, f.t) * (1 - ss(wake, wake + .6, f.t)); lx, ly, _ = cam.pt(*P(1330, 1940)); night(f, nn, lx, ly); f.dark = nn > .5
    f.dof(330, 1400, 6, 5)
    if nn > 0:                                                     # moon and snoring
        with f.fade(nn):
            mx, my = 800, 400; A_, B_ = skia.Path(), skia.Path(); A_.addCircle(mx, my, 80); B_.addCircle(mx + 38, my - 22, 70); f.c.drawPath(skia.Op(A_, B_, skia.PathOp.kDifference_PathOp), skia.Paint(AntiAlias=True, Color=rgba((255, 244, 206))))
            for i in range(3): v = ((f.t - b1) * .42 + i / 3) % 1; f.text("z", 250 + 120 * v + 14 * math.sin(v * 9), 640 - 260 * v, 60 + 70 * v, (222, 230, 255), "it", a=math.sin(math.pi * v))
    if f.t > b3 - .4:
        X = np.linspace(-430, 430, 140); Yh = lambda x: -150 * np.exp(-((x + 150) / 150) ** 2) + 210 * np.exp(-((x - 235) / 135) ** 2) + 60; go = ss(f.cue("worked") - .3, down + .2, f.t); bx = lerp(-60, 235, go)
        with f.sheet(cam):
            f.ink(np.c_[HX + X, HY + Yh(X)], INK, 7, f.p(b3 - .2, .8), wob=.8); f.math(r"\theta\;\leftarrow\;\theta\;\class{s}{-}\;\nabla\class{r}{R}", HX, HY - 385, 94, INK, p=f.p(b3 - .1, .8, clamp), cols={"s": RED, "r": ORANGE})
            f.tick(HX + 360, HY - 260, 34, f.on("perfectly.", .4), 12, GREEN); f.text("the maths", HX + 300, HY - 236, 60, GREEN, "it", "r", p=f.on("maths", .5, 3)); f.text("best", HX - 150, HY - 150, 52, ORANGE, p=f.p(b3 + .3, .5)); f.text("worst", HX + 235, HY + 360, 60, RED, p=f.p(down, .5))
            sl = (Yh(bx + 2) - Yh(bx - 2)) / 4; a = math.atan(sl); ln = 150 * (1 - go) + 0; by = Yh(bx) - 30
            if go < .97: f.arrow(HX + bx + 24, HY + by - 20, HX + bx + 24 + 130 * math.cos(a), HY + by - 20 + 130 * math.sin(a), RED, 9, f.p(b3 + .3, .4), 28, a=1 - ss(.85, .97, go))
            f.pulse(HX + 235, HY + Yh(235.), down + .25, 40, 620, 1.4, RED)
        f.ball(cam, HX + bx, HY + by, 0, 30, BLUE, shadow=0)


# ------------------------------------------------------------------ over-optimisation
# Read off Gao et al., figure 1b, smallest reward model (3M): x is KL distance, on the paper's square-root axis
GOLD = [(0, 0), (.8, .13), (2, .30), (3, .37), (5, .455), (7, .51), (10, .53), (14, .565), (17, .585), (20, .55), (25, .535), (28, .53), (33, .445), (38, .425), (44, .37), (50, .335), (55, .275), (62, .265), (68, .21), (75, .175), (81, .10), (89, .05), (94, .0)]
PROXY = [(0, 0), (2, .33), (4, .47), (6, .60), (9, .72), (12, .83), (16, .92), (20, .98), (26, 1.05), (33, 1.12), (42, 1.20), (52, 1.27), (63, 1.35), (75, 1.42), (94, 1.52)]


@shot
def a4_goodhart(f):
    b1, b2, b3 = f.at(1), f.at(2), f.at(3); turn = f.cue("turns,"); beats = [f.cue(w, 3) for w in ("Longer.", "Smoother.", "More", "Not")]
    cam = f.cam((0, Cam(0, -230, 1.16, tilt=26, roll=-4)), (b1 - .5, Cam(0, -200, 1.12, tilt=16, roll=-2)), (b1 + .3, Cam(0, -90, 1.02, tilt=9, roll=-1)), (b3 - .3, Cam(0, -80, 1.06, tilt=7, roll=1)), (f.dur, Cam(0, -80, 1.1, tilt=4, roll=-1)))
    f.page(cam, "gao_overopt", 0, -90, 1000, hl={"title": f.p(.2, 1.2)}); hush(f)
    u = f.p(b1 - .75, .7); x0, y0, w, h = -360, 180, 760, 440; X = lambda k: x0 + w * np.sqrt(np.asarray(k, float)) / math.sqrt(100); Y = lambda s: y0 - h * np.asarray(s, float) / 1.55
    if u > 0:
        with f.card(cam, 0, -20 + 1500 * (1 - u), 940, 720, 20 + 90 * (1 - u), .8, a=clamp(u * 3)):
            f.ink(P_line(x0, y0, x0 + w + 40, y0), INK, 5, f.p(b1 - .3, .5), wob=.5); f.ink(P_line(x0, y0, x0, y0 - h - 40), INK, 5, f.p(b1 - .3, .5), wob=.5); f.text("score", x0 - 12, y0 - h - 54, 44, INK, "it", "l", p=f.p(b1 - .1, .4)); f.text("how hard you push", x0 + w + 40, y0 + 54, 44, INK, "it", "r", p=f.p(b1, .5))
            g, p = np.array(GOLD), np.array(PROXY); prog = .40 * smooth((f.t - b1 - .1) / max(.5, turn - b1 - .2)) + .60 * smooth((f.t - turn + .2) / 2.2); pr = clamp((f.t - b1 - .1) / max(1, b2 - b1 + .4))
            pp = P_curve(np.c_[X(p[:, 0]), Y(p[:, 1])], 6); f.ink(pp, ORANGE, 9, ease_io(pr), wob=.4); gp = np.c_[X(g[:, 0]), Y(g[:, 1])]
            pk = arclen(gp); ip = 8; up_ = pk[ip] / pk[-1]; f.ink(gp, INK, 9, min(prog, up_), wob=.3); f.ink(gp, RED, 9, prog, wob=.3, u0=up_) if prog > up_ else None
            q = along(gp, prog); f.dot(q[0], q[1], 16, INK if prog <= up_ else RED); q2 = along(pp, ease_io(pr)); f.dot(q2[0], q2[1], 16 * (pr > 0), ORANGE)
            f.text("the reward model's score", x0 + 130, y0 - h - 6, 48, ORANGE, "it", "l", p=f.on("score", .6, 1)); f.text("the real quality", x0 + 470, y0 - 212, 50, RED, "it", "l", p=f.on("quality", .6, 2))
            f.text("“Real quality” here is a larger reward model, standing in for people.", 0, 312, 26, GREY, "cap", p=f.p(b2 - .2, .9))
    v = f.p(b3 - .45, .6)
    if v > 0:
        with f.card(cam, 0, -14 + 860 * (1 - v), 960, 790, 90, -1.0, (253, 252, 246), a=clamp(v * 3)):
            L, S, M, N = beats; ty = lambda t, n: (f.t - t + .15) * n; f.typed("What is 17 x 24?", -410, -270, 46, INK, (f.t - b3 + .4) * 80)
            y = -160.0; is_ = f.t > L + .1
            for t, line, n in ((M, "What a brilliant question!", 42), (S, "After careful consideration,", 46), (L, "the answer you are looking for", 52)): f.typed(line, -410, y, 44, BLUE, ty(t, n)); y += 74 * ss(t - .45, t - .15, f.t)   # each new line pushes the answer down
            f.typed("is 398." if is_ else "398.", -410, y, 44, BLUE)
            f.text("score", -410, 262, 50, ORANGE, "it", "l"); lv = .22 + sum(.25 * f.p(t + .1, .5) for t in (L, S, M)); f.c.drawRect(skia.Rect(-270, 230, -270 + 660 * lv, 264), skia.Paint(AntiAlias=True, Color=rgba(ORANGE))); f.ink(P_rect(-270, 230, 390, 264), INK, 3.4, wob=.4)
            xx = -410 + text_w("cap", 44, "is "); ww = text_w("cap", 44, "398"); r = f.p(N + .25, .4); f.strike(xx - 12, 52, xx + ww + 14, 42, r, 8); f.text("408", xx + ww + 70, 68, 84, GREEN, "it", "l", p=f.p(N + .65, .4)); f.ink(P_arc(xx + ww / 2, 47, 76, -80, 285, 40, ry=48), RED, 6, f.p(N, .4), wob=.8)
    f.dof(300, 1400, 6, 4)


# ------------------------------------------------------------------ DPO
@shot
def a4_dpo(f):
    b1, b2 = f.at(1), f.at(2); judge, dice = f.cue("judge") - .1, f.cue("dice.") - .1; join = f.cue("straight") - .1; tab = f.cue("only", 2) - .45; TY = 1750
    _, p0 = f.page_xy("dpo", 850, 330, w=1000, y=0); Y0 = -560 - p0; px, py = f.page_xy("dpo", 850, 330, w=1000, y=Y0)
    cam = f.cam((0, Cam(px, py + 370, 1.0, tilt=30, roll=4)), (b1 - 1.2, Cam(px, py + 350, 1.12, tilt=18, roll=2)), (b1 - .55, Cam(0, -90, 1.0, tilt=20, yaw=-5, roll=-1)), (tab, Cam(0, -90, 1.06, tilt=16, yaw=4, roll=1)), (tab + .8, Cam(0, TY, .98, tilt=48, yaw=-12, roll=-1, cy=-50)), (f.dur, Cam(0, TY - 10, 1.06, tilt=44, yaw=-2, roll=1, cy=-50)))
    ex = f.p(b1 - 1.15, .6, ease_in)
    if ex < 1: f.page(cam, "dpo", 0, Y0 - 2600 * ex, 1000, hl={"title": f.p(.35, 1.5)}); hush(f, 1 - clamp(ex * 4))
    if b1 - 1.35 < f.t < tab + .8:
        ys = [-500, -270, -40, 190]; lj, ld = f.p(judge, .7, smooth), f.p(dice, .7, smooth); jn = f.p(join, .7); d = f.p(join - .1, .6, ease_io) * 110; ys[0] += d; ys[3] -= d
        with f.sheet(cam):
            for i in range(3):
                a = (1 - lj) * (1 - (ld if i else 0)); g = f.p(b1 - .62 + i * .1, .35)
                if a > .01: f.arrow(0, ys[i] + 96, 0, ys[i + 1] - 96, INK, 6, g, 22, a)
            f.arrow(0, ys[0] + 100, 0, ys[3] - 104, BLUE, 14, jn, 44); f.pulse(0, (ys[0] + ys[3]) / 2, join + .4, 80, 760, 1.4, BLUE)
        for i, (nm, off, r) in enumerate((("pairs", 0, -1), ("the judge", lj, 1.4), ("the dice", ld, -1.2), ("the policy", 0, .8))):
            u = f.p(b1 - .85 + i * .1, .4); s = -1 if i == 1 else 1
            if u <= 0 or off >= 1: continue
            with f.card(cam, s * 900 * off ** 2, ys[i] - 60 * off, 420, 160, 12 + 420 * off, r + s * 16 * off, a=clamp(u * 3), shadow=.3 * (1 - .4 * off)):
                f.text(nm, 0 if i not in (0, 2) else 36, 20, 68, (INK, ORANGE, INK, BLUE)[i], "it")
                if i == 0:
                    for j in range(2): f.ink(P_rect(-176 + j * 30, -44 + j * 16, -128 + j * 30, 24 + j * 16, 6), INK, 3.4, wob=.3, seed=j)
                if i == 2: f.ink(P_rect(-170, -34, -104, 32, 6), INK, 4, wob=.4); [f.dot(-137 + a * 17, -1 + b * 17, 5.5, INK) for a, b in ((-1, -1), (1, 1), (0, 0), (1, -1), (-1, 1))]
        f.dof(330, 1400, 5, 5)
    if f.t > tab - .2:                                            # a table, some answers on it, and everything it will never see
        f.box(cam, -350, TY - 330, 350, TY + 210, 0, 60, WOOD, top=(196, 152, 108), shadow=.4)
        rng = np.random.default_rng(5)
        with f.sheet(cam):
            for i, (x, y) in enumerate(((-440, -560), (-180, -610), (90, -590), (360, -560), (-500, -240), (500, -260), (-520, 60), (520, 40), (-440, 330), (-150, 400), (150, 395), (430, 330))):
                g = f.p(tab + .5 + i * .05, .5); r = math.radians(rng.normal() * 9); c, s = math.cos(r), math.sin(r); q = P_rect(-62, -78, 62, 78, 8) @ np.array([[c, s], [-s, c]]) + [x, TY + y]; f.ink(q, (150, 155, 166), 4, g, .8, dash=(15, 12), wob=.4, seed=i); f.text("?", x, TY + y + 26, 78, (150, 155, 166), "it", p=g)
        for i in range(6):
            x, y = (-210 + 210 * (i % 3)), -190 + 250 * (i // 3); g = f.p(tab + .15 + i * .06, .45)
            if g <= 0: continue
            for j in (1, 0):
                with f.card(cam, x + j * 40 - 16, TY + y + j * 26 - 10, 128, 158, 61 + 3 * (1 - j) + 160 * (1 - g), (j * 9 - 4) + rng.normal() * 2, a=g, shadow=.25, thick=3): lines(f, -46, -42, 92, 4, 24, SOFT if j == 0 else PALE, 5, seed=i * 2 + j); check(f, 34, 50, 15, 1, 7) if j == 0 else None
        with f.sheet(cam): f.pulse(0, TY - 60, f.cue("table.") - .1, 200, 900, 1.6, BLUE)
        f.dof(380, 1400, 6, 5)
    f.text("DPO", W / 2, 336, 150, BLUE, p=f.p(b1 - .8, .5), a=1 - ss(tab - .1, tab + .3, f.t), halo=.8)
