"""Act 6, "The machine": what a reasoning model is made of, how it is trained, and how its thinking is spent."""
from shots.cast import *
from shots.act5 import chip, veil


def slab(f, cam, x, y, w, d, h, col, a=1.0, z=0.0, shadow=.22):
    f.box(cam, x - w / 2, y - d / 2, x + w / 2, y + d / 2, z, z + h, col, a, top=mixc(col, (255, 255, 255), .3), shadow=shadow)


@shot
def a6_same(f):
    no, tr, one, sp, th, an = f.cue("nothing."), f.at(2), f.cue("One"), f.at(3), f.at(4), f.cue("Then,"); k = "attention"; PX = 1350; pt = lambda x, y: f.page_xy(k, x, y, PX, 0, 1080); dx, dy = pt(1004, 650); RX = 3400
    NB, n = 74, 80; ly = lambda i: 900 - i * 58; lx = lambda i: RX + 120 * math.sin(i * .13); head = 3 * f.p(sp + .2, 1.2) + ease_in((f.t - th) / max(an - th, .5), 1.7) * (NB - 3) + clamp((f.t - an - .1) / .8) * 6
    cam = f.cam((0, Cam(0, -40, 1.0, tilt=62, yaw=-26, roll=-1, cy=210)), (no - .5, Cam(0, -40, 1.0, tilt=60, yaw=2, cy=180)), (tr - .2, Cam(0, -40, 1.06, tilt=60, yaw=10, cy=190)), (tr + .55, Cam(pt(850, 650)[0], dy + 60, 1.2, tilt=22, roll=-3)), (one - .1, Cam(dx, dy + 40, 1.75, tilt=14, roll=0)), (sp - .2, Cam(dx, dy + 20, 1.85, tilt=12, roll=1)), (sp + .6, Cam(RX, ly(4), 1.25, tilt=56, yaw=-14, cy=60)), (th, Cam(RX, ly(5), 1.2, tilt=56, yaw=-12, cy=60)), (an - .1, Cam(RX, ly(66), 1.0, tilt=56, yaw=-6, cy=80)), (min(an + 1.1, f.dur - .3), Cam(RX - 20, ly(37), .28, tilt=36, yaw=-3, cy=-130)), (f.dur + .01, Cam(RX - 20, ly(37), .292, tilt=34, yaw=0, cy=-130)))
    if th < f.t: w = 1 - ss(an + .05, an + .9, f.t); cam = replace(cam, y=lerp(cam.y, ly(max(head - 2.5, 5)), w * ss(th, th + .5, f.t)), x=lerp(cam.x, lx(head), .7 * w))
    if f.t < tr + .65:
        sp_ = 1 + .55 * f.p(.15, 1.0, ease_io) * (1 - f.p(no - .45, .5, ease_io)); stack(f, cam, 0, -60, 12, 470, 330, 60, 44, 1, [(no + .05, 1.0)], spread=sp_); p = f.p(.7, .5) * (1 - f.p(no - .5, .3))
        for i, s in ((2, "look back"), (3, "think it over"), (7, "look back"), (8, "think it over")): x, y, _ = cam.pt(245, 60, 60 + 44 * sp_ * i); f.text(s, x + 16, y + 10, 38, BLUE if i % 5 == 2 else GREY, align="l", p=p, halo=.8)
    if tr - .4 < f.t < sp + .7:
        f.page(cam, k, PX, 0, 1080)
        with f.sheet(cam):
            b = f.artifact(k)["highlights"]["decoder"][0]; x0, y0 = pt(b[0] - 10, b[1] - 10); x1, y1 = pt(b[2] + 8, b[3] + 8); f.ink(P_rect(x0, y0, x1, y1), BLUE, 6, f.p(tr + .5, 1.2), wob=1.2)
            for j in range(4):
                v = (f.t - one - j * .55) / .9
                if 0 < v < 1: x, y = pt(1004, lerp(1090, 215, v)); f.dot(x, y, 12, BLUE); f.ring(x, y, 22, BLUE, 5, .5, 3)
    if f.t > sp - .4:
        for i in range(n - 1, -1, -1):
            q = clamp(head + 1.2 - i); X, Y, k_ = cam.pt(lx(i), ly(i))
            if q <= 0 or not -120 < Y < H + 160: continue
            fin = i >= NB; R = np.random.default_rng(i); h = 34 * overshoot(q) + 14 * math.exp(-((head - i) / 1.4) ** 2); w = 90 + 110 * float(R.random()); slab(f, cam, lx(i), ly(i), 210 if fin else w, 40, h, (30, 32, 40) if fin else mixc(BLUE, (125, 165, 255), .5 * float(R.random())), clamp(q * 2))
        g = f.p(an - .3, .5)
        with f.upright(cam, lx(5) - 170, ly(5)): f.text("thinking", 0, 0, 84, BLUE, align="r" if 0 else "c", p=f.p(th - .1, .6), a=1 - f.p(th + 1.0, .4), halo=.6)
        X, Y, _ = cam.pt(lx(36) - 130, ly(36)); f.text("thinking", X - 20, Y, 88, BLUE, align="r", p=f.p(an + .5, .5), halo=.6)
        X, Y, _ = cam.pt(lx(NB + 3) + 130, ly(NB + 3)); f.text("answer", X + 20, Y + 16, 88, INK, align="l", p=f.p(an + .7, .5), halo=.6)
    f.dof(420, 1400, 6, 6)
    if f.t < tr + .1: f.text("almost nothing", W / 2, 360, 120, RED, p=f.p(no - .35, .6), a=1 - f.p(tr - .25, .3))


@shot
def a6_attend(f):
    lb, mi, see, ch = f.cue("looks"), f.at(1), f.at(2), f.cue("change")
    T = [("17 × 20", -250, -430, INK), ("= 340", 60, -430, INK), ("17 × 4", -250, -200, INK), ("= 78", 60, -200, RED), ("340 + 78", -230, 30, INK), ("= 418", 90, 30, RED), ("Wait,", -270, 260, BLUE), ("17 × 4", 0, 260, BLUE), ("= 68", 260, 260, GREEN), ("= 408", 60, 490, GREEN)]
    when = [-1, -1, -1, -1, -1, .15, mi + .9, see + .1, ch - .1, ch + .75]; when[6] = see - .55
    cam = f.cam((0, Cam(-10, -190, 1.3, tilt=34, yaw=-9, roll=-2, cy=-110)), (mi, Cam(0, -170, 1.28, tilt=36, yaw=-3, cy=-110)), (see - .4, Cam(0, -150, 1.24, tilt=36, yaw=1, cy=-110)), (see + .6, Cam(0, 10, 1.12, tilt=36, yaw=4, cy=-110)), (f.dur, Cam(0, 30, 1.1, tilt=35, yaw=8, roll=1, cy=-120)))
    def arc(i, j, col, w, p, a=1.0, h=1.0, seed=0):
        """An arch of light from word i back to word j, standing up off the page."""
        (x0, y0), (x1, y1) = T[i][1:3], T[j][1:3]; t = np.linspace(0, 1, 26); d = math.hypot(x1 - x0, y1 - y0); same = (x0 > 0) == (x1 > 0) and abs(y1 - y0) > 40; out = (150 if x0 > 0 else -45) * same; s0 = (1 if x0 > 0 else -1) * 78 * same; wd = text_w("it", 74, T[j][0]) / 2 + 26; s1 = (wd if x0 > 0 else -wd) if same else (wd if x0 > x1 else -wd); f.ink3(cam, np.c_[lerp(x0 + s0, x1 + s1, t) + out * np.sin(math.pi * t), lerp(y0 - 58, y1 - 16, t), (30 + .30 * d * h) * np.sin(math.pi * t)], col, w, p, a, wob=.3, seed=seed)
    with f.sheet(cam):
        for i, (s, x, y, c) in enumerate(T):
            p = f.p(when[i], .4, overshoot)
            if p <= 0: continue
            bad = i in (3, 5) and f.t > mi; hot = c if (bad or i > 5) else INK; w = text_w("it", 74, s) + 44
            f.fill(P_rect(x - w / 2 + 7, y - 64 + 9, x + w / 2 + 9, y + 32 + 9, 3), (10, 12, 20), .18 * clamp(p), 9); f.fill(P_rect(x - w / 2, y - 64, x + w / 2, y + 32, 3), (253, 253, 250), clamp(p)); f.text(s, x, y, 74, hot, a=clamp(p))
        f.ink(P_rect(-60, -286, 178, -146), RED, 8, f.p(f.cue("mistakes.") - .1, .5), wob=1.6)
        if f.t > ch: f.strike(-30, -214, 150, -236, f.p(ch, .3), 9); f.strike(5, 16, 180, -6, f.p(ch + .4, .3), 9); f.tick(255, 470, 34, f.p(ch + 1.2, .4), 11); f.pulse(60, 470, ch + 1.1, 90, 900, 1.4, GREEN)
    a5 = 1 - f.p(see - .5, .4)
    for j in range(5): arc(5, j, BLUE, 5, f.p(lb + .0 + j * .09, .5), .8 * a5 * (1 if j != 3 or f.t < mi else 0), seed=j)
    if mi - .1 < f.t: arc(5, 3, RED, 8, 1, f.p(mi, .3) * a5)
    q = f.p(f.cue("see") - .15, .6)
    for j in range(6): arc(6, j, BLUE, 4, f.p(see - .3 + j * .05, .5), .35 * (1 - .5 * f.p(ch, .5)) * (j != 3), seed=20 + j)
    if q > 0: arc(6, 3, RED, 11, q, 1, 1.1); x, y, _ = cam.pt(60, -200, 20); f.ring(x, y, 90 + 8 * math.sin(f.t * 5), RED, 7, .6 * q * (1 - f.p(ch, .4)), 5)
    if f.t > ch + .7: arc(9, 8, GREEN, 6, f.p(ch + .75, .5), .9); arc(9, 1, GREEN, 6, f.p(ch + .8, .6), .9)
    f.dof(330, 1420, 5, 5)


@shot
def a6_search(f):
    b1, b2, dr = f.at(1), f.at(2), f.cue("dropped"); k = "r1_mcts"; PX = 1500; pt = lambda x, y: f.page_xy(k, x, y, PX, 0, 1080); hx, hy = pt(850, 1040); mx, my = pt(800, 1800); WX = 3000
    cam = f.cam((0, Cam(0, -160, 1.12, tilt=24, roll=-4)), (b1 - .2, Cam(0, -120, 1.05, tilt=18, roll=0)), (b1 + .55, Cam(hx - 40, hy + 120, 1.35, tilt=20, roll=2)), (f.cue("tree") + .1, Cam(mx - 60, my + 30, 1.55, tilt=14, roll=0)), (b2 - .2, Cam(mx - 40, my + 30, 1.65, tilt=11, roll=-1)), (b2 + .6, Cam(WX, -90, 1.0, tilt=20, roll=2, cy=-150)), (f.dur, Cam(WX, -90, 1.04, tilt=13, roll=-1, cy=-150)))
    if f.t < b1 + .65:                                              # the search engine of the game machines: every move, to every depth
        r = np.random.default_rng(3); lv = [(0, -560)]; q0 = f.p(-.2, 1.9, clamp)
        with f.sheet(cam):
            for L in range(1, 5):
                n = 3 ** L if L < 4 else 54; nx = [(-450 + 900 * (i + .5) / n, -560 + 215 * L) for i in range(n)]
                for i, (x, y) in enumerate(nx): px, py = lv[i * len(lv) // n]; f.ink(P_curve([(px, py), (px * .4 + x * .6, py + 100), (x, y)], 8), mixc(INK, GREY, L / 4), max(1.6, 5 - L), clamp(q0 * 5 - L + 1), .85, wob=.3, seed=i, taper=False)
                for i, (x, y) in enumerate(nx):
                    if q0 * 5 > L: (f.fill(P_rect(x - 24 / L ** .5, y - 24 / L ** .5, x + 24 / L ** .5, y + 24 / L ** .5, 2), (252, 252, 249)), f.ink(P_rect(x - 24 / L ** .5, y - 24 / L ** .5, x + 24 / L ** .5, y + 24 / L ** .5, 4), INK, 3, 1, wob=.3)) if L < 3 else f.dot(x, y, 7 if L < 4 else 4, INK)
                lv = nx
            f.dot(0, -560, 22, INK); f.cross(0, -130, 330, f.p(f.cue("engine") - .1, .7), 20)
    if b1 - .4 < f.t < b2 + .7: f.page(cam, k, PX, 0, 1080, hl={"heading": f.p(b1 + .35, .6), "mcts": f.p(f.cue("tree") + .1, .6), "challenge": f.p(dr, .8)})
    if f.t > b2 - .4:
        P = [P_curve([(0, 420), (-30, 300), (-150, 190), (-250, 60)], 16), P_curve([(-250, 60), (-190, 150), (-80, 210), (0, 170)], 14), P_curve([(0, 170), (110, 60), (190, -60), (250, -190)], 16), P_curve([(250, -190), (200, -90), (110, -20), (50, -90)], 14), P_curve([(50, -90), (-20, -230), (-40, -380), (0, -540)], 18)]
        ws = [("Try this.", -250, 0, INK), None, ("Hmm, no.", 260, -240, INK), ("Wait.", 95, 60, BLUE), ("Yes.", 0, -590, GREEN)]; L = f.dur - b2 - 1.3
        with f.sheet(cam):
            for i, q in enumerate(P):
                t0 = b2 + .1 + L * i / 5; p = f.p(t0, L / 5 + .1, smooth); back = i in (1, 3)
                f.ink(q + ([WX, 0]), BLUE if not back else (140, 160, 220), 9 if not back else 5, p, 1, wob=.5, seed=i, dash=(18, 13) if back else None, taper=False)
                if 0 < p < 1: z = along(q, p); f.dot(z[0] + WX, z[1], 17, BLUE)
                if ws[i]: s, x, y, c = ws[i]; f.text(s, WX + x, y, 88 if i < 4 else 120, c, p=f.p(t0 + L / 5 - .15, .4), halo=1)
            f.dot(WX, 420, 18, INK); f.pulse(WX, -560, b2 + .1 + L, 60, 900, 1.4, GREEN)
    f.dof(400, 1370, 6, 6)


def _oval(rx=345, ry=390, k=.55):
    """The belt: a rounded loop that starts bottom left and runs up past the writers, over the top, down past the learner, and home."""
    a = np.radians(np.linspace(135, 495, 160)); c, s = np.cos(a), np.sin(a); return np.c_[rx * np.sign(c) * np.abs(c) ** k, ry * np.sign(s) * np.abs(s) ** k]


_BELT = _oval()


@shot
def a6_factory(f):
    b1, b2, b3, b4 = (f.at(i) for i in range(1, 5)); rd = f.cue("starts") if any(w.text.startswith("starts") for w in f.s.beats[4].words) else b4 + 1.5
    cam = f.cam((0, Cam(20, 0, .72, tilt=50, yaw=-26, roll=-1, cy=-60)), (b1 - .2, Cam(20, 0, .76, tilt=50, yaw=-20, roll=0, cy=-60)), (b1 + .6, Cam(-270, 20, 1.12, tilt=50, yaw=-14, cy=-60)), (b2 - .15, Cam(-250, 0, 1.12, tilt=50, yaw=-12, cy=-60)), (b2 + .6, Cam(20, -300, 1.2, tilt=52, yaw=-4, cy=-20)), (b3 - .15, Cam(30, -300, 1.2, tilt=52, yaw=0, cy=-20)), (b3 + .6, Cam(330, 0, 1.12, tilt=50, yaw=10, cy=-60)), (b4 - .1, Cam(320, 0, 1.12, tilt=50, yaw=12, cy=-60)), (b4 + .8, Cam(40, 0, .74, tilt=50, yaw=14, cy=-40)), (f.dur, Cam(40, 0, .72, tilt=48, yaw=24, roll=1, cy=-40)))
    g = f.p(-.4, 1.0, clamp); acc = max(0, f.t - b4); spd = .085; ph = f.t * spd + .5 * .11 * acc ** 2 * .9; on = lambda t0, t1=1e9: f.p(t0 - .1, .4) * (1 - f.p(t1 - .1, .4))
    w1, w2, w3 = max(on(b1, b2), on(b4 + .3)), max(on(b2, b3), on(b4 + .3)), max(on(b3, b4), on(b4 + .3))
    with f.sheet(cam):
        for d in (-46, 46):
            n = np.gradient(_BELT, axis=0); n = np.c_[-n[:, 1], n[:, 0]] / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); f.ink(_BELT + n * d, INK, 5, g, 1, wob=.4, seed=d)
        L = float(arclen(_BELT)[-1]); m = int(L / 58)
        for i in range(m):
            u = ((i / m) + ph) % 1; a_, b_ = along(_BELT, u), along(_BELT, min(.9999, u + .002)); t = np.array(b_) - a_; t = t / (np.linalg.norm(t) + 1e-6); nn = np.array([-t[1], t[0]]); f.ink(P_line(*(a_ - nn * 42), *(a_ + nn * 42), 4), (178, 182, 190), 3, 1, .8 * g, wob=.1)
    items = []
    for j in range(12):                                             # answers riding the belt: blank -> written -> marked -> spent
        u = (j / 12 + ph) % 1; x, y = along(_BELT, u); ok = (j * 5) % 12 in (0, 3, 4, 7, 10)
        items.append((y * math.cos(math.radians(cam.yaw)) + x * math.sin(math.radians(cam.yaw)), "page", x, y, u, ok, j))
    def paper(x, y, u, ok, j):
        if u > .66 or u < .015:                                     # the way home: new numbers, not pages
            f.ball(cam, x, y, 26, 24, ORANGE, g, .25); return
        with f.card(cam, x, y, 92, 118, 14, rot=0, a=g, shadow=.25):
            w = clamp((u - .035) / .17)
            for k in range(5): f.ink(P_line(-34, -40 + k * 19, 34 if k < 4 else 6, -40 + k * 19, 5), BLUE, 4.5, clamp(w * 5 - k), 1, wob=.8, seed=j + k)
            if u > .375: q = clamp((u - .375) / .02); (f.tick(8, 8, 32, q, 10) if ok else f.cross(4, 4, 30, q, 10))
    # stations
    for i, (x, y) in enumerate(((-520, 200), (-540, 20), (-520, -160))): items.append((y * .8 - 400 + i, "w", x, y))
    for it in sorted(items, key=lambda s: (s[3])):
        if it[1] == "page" and it[3] < -250: paper(*it[2:])
    # the checker: a green gate over the far side of the belt
    gz = 210 * g; f.box(cam, -72, -480, -48, -320, 0, gz, mixc((90, 150, 120), GREEN, w2), g, shadow=.2); f.box(cam, 48, -480, 72, -320, 0, gz, mixc((90, 150, 120), GREEN, w2), g, shadow=.2); f.box(cam, -84, -490, 84, -310, gz, gz + 40, mixc((90, 150, 120), GREEN, w2), g, top=mixc(GREEN, (255, 255, 255), .25), shadow=0)
    for it in sorted(items, key=lambda s: (s[3])):
        if it[1] == "page" and it[3] >= -250: paper(*it[2:])
    for i, (x, y) in enumerate(((-520, -160), (-540, 20), (-520, 200))): f.ball(cam, x, y, 52 + 10 * w1 * abs(math.sin(f.t * 6 + i)), 52 * clamp(g * 1.4), mixc((110, 135, 205), BLUE, w1), 1, .3)
    f.box(cam, 440, -190, 680, 210, 0, 46, (74, 78, 92), g, top=(238, 238, 234), shadow=.25)
    with f.sheet(cam, 47):
        for i in range(3):
            for j in range(4):
                x, y = 490 + i * 70, -140 + j * 97; an = float(noise1(i * 3.1 + j * 1.7, 4)) * 2.4 + w3 * 1.5 * math.sin(f.t * 5 + i * 2 + j); f.ink(P_arc(x, y, 26, 0, 360, 20), INK, 3.5, 1, g, wob=.2); f.ink(P_line(x, y, x + 24 * math.sin(an), y - 24 * math.cos(an), 4), mixc(INK, ORANGE, w3), 6, 1, g, wob=.1)
    for s, x, y, z, w, c in (("writers", -560, -190, 170, w1, BLUE), ("checker", 0, -400, 330, w2, GREEN), ("learner", 560, -190, 130, w3, ORANGE)):
        X, Y, k = cam.pt(x, y, z); f.text(s, X, Y, (62 + 14 * w) * (.55 + .45 * k), mixc(GREY, c, w), p=f.p(.35, .7), halo=.9)
    if f.t > b4: f.pulse(W / 2, 880, b4 + .4, 200, 1000, 1.6, ORANGE)
    f.dof(330, 1420, 5, 5)
    r = int(1 + acc ** 2.2 * 6)
    if acc > .4: f.text(f"round {r:,}", W / 2, 320, 78, INK, a=f.p(b4 + .4, .4))


@shot
def a6_dial(f):
    tu, b1, ten, vo, b2, b3, th = f.cue("dial"), f.at(1), f.cue("Or", 1), f.cue("vote."), f.at(2), f.at(3), f.cue("think.", 3); X1, X2 = 1350, 2900
    cam = f.cam((0, Cam(-20, -160, 1.2, tilt=36, yaw=-14, roll=-2)), (b1 - .1, Cam(0, -130, 1.02, tilt=28, yaw=-4)), (ten - .15, Cam(0, -90, 1.04, tilt=24, yaw=3)), (ten + .55, Cam(X1, -130, .98, tilt=20, roll=1, cy=-150)), (b3 - .2, Cam(X1, -130, 1.03, tilt=14, roll=-1, cy=-150)), (b3 + .55, Cam(X2, -40, 1.0, tilt=58, yaw=-16, cy=140)), (f.dur, Cam(X2, -40, 1.0, tilt=57, yaw=8, cy=170)))
    if f.t < ten + .65:
        turn = lerp(-125, 20, f.p(tu - .35, 1.1, ease_io)) + 105 * f.p(b1 + .15, max(ten - b1 - .2, .8), ease_io); u = (turn + 125) / 250; cy_ = -330
        with f.sheet(cam):
            f.fill(P_arc(16, cy_ + 20, 236, n=60), (10, 12, 20), .22, 22); f.fill(P_arc(0, cy_, 232, n=60), (252, 252, 249)); f.ink(P_arc(0, cy_, 232, n=60), INK, 7, f.p(-.3, .8), wob=.8)
            for i in range(26): a = math.radians(-125 + i * 10 - 90); on = i * 10 <= turn + 125; r0 = 268; f.ink(P_line(r0 * math.cos(a), cy_ + r0 * math.sin(a), (r0 + (34 if i % 5 == 0 else 20)) * math.cos(a), cy_ + (r0 + (34 if i % 5 == 0 else 20)) * math.sin(a), 4), BLUE if on else GREY, 7 if on else 4, f.p(i * .015, .3), wob=.2)
        f.box(cam, -4, cy_ - 4, 4, cy_ + 4, 0, 1, INK, .01, shadow=0)
        with f.sheet(cam, 40):
            f.fill(P_arc(0, cy_, 150, n=50), (10, 12, 20), .16, 16); f.fill(P_arc(0, cy_, 146, n=50), mixc((236, 240, 250), BLUE, .12 + .5 * u)); f.ink(P_arc(0, cy_, 146, n=50), BLUE, 5, 1, wob=.4); a = math.radians(turn - 90); f.ink(P_line(30 * math.cos(a), cy_ + 30 * math.sin(a), 118 * math.cos(a), cy_ + 118 * math.sin(a), 6), INK, 15, 1, wob=.1, taper=False)
        with f.sheet(cam):
            f.text("quick", -300, -90, 52, GREY, p=f.p(.1, .5)); f.text("long", 300, -90, 52, BLUE, p=f.p(.2, .5)); tot = 60 + 3000 * u ** 1.6
            for i in range(5):
                if tot > i * 780: scrawl(f, -390, 40 + i * 76, 780, 900 + i, clamp((tot - i * 780) / 780), BLUE, 4.5)
    if ten - .4 < f.t < b3 + .65:
        r = np.random.default_rng(6); ans = ["408", "408", "418", "408", "408", "398", "408", "408", "418", "408"]; xs = np.linspace(-430, 430, 10)
        with f.sheet(cam):
            f.dot(X1, 330, 24, INK, f.p(ten - .2, .3)); f.math(r"17\times 24", X1, 415, 64, INK, p=f.p(ten, .5)); srt = [i for i in range(10) if ans[i] == "408"]; v = f.p(vo - .15, .8, ease_io)
            for i in range(10):
                p = f.p(ten + .1 + i * .06, .8, smooth); good = ans[i] == "408"; pts = [(X1, 330)] + [(X1 + xs[i] * q + r.normal() * 30, 330 - 440 * q) for q in (.25, .5, .75)] + [(X1 + xs[i], -110)]; f.ink(P_curve(pts, 12), BLUE if good else (170, 176, 190), 5 if good else 3.5, p, 1 - .6 * v * (not good), wob=.6, seed=i, taper=False)
                if p > .95:
                    k = srt.index(i) if good else 0; x = lerp(xs[i], -300 + (k % 4) * 200 if good else xs[i], v); y = lerp(-140 - (i % 2) * 46, -430 + (k // 4) * 86 if good else -140 - (i % 2) * 46, v); f.text(ans[i], X1 + x, y, 54 + 12 * v * good, GREEN if good and v > .3 else INK, p=1, a=1 - .65 * v * (not good), halo=.8)
            f.text("7 of 10", X1, -610, 130, GREEN, p=f.p(vo + .4, .5)); f.pulse(X1, -400, b2, 200, 1000, 1.5, GREEN)
    if f.t > b3 - .4:
        h1 = 420 * f.p(b3 + .1, .9, ease_io); q = f.p(f.cue("Now", 3) - .1, .3); h2 = max(2, 620 * f.p(f.cue("Now", 3), max(th - f.cue("Now", 3) + .9, 1), ease_io))
        n1, n2 = int(h1 / 30) + 1, int(h2 / 30) + 1
        for x, n, h, c in ((-210, n1, h1, (205, 150, 70)), (210, n2, h2, BLUE)):
            for i in range(n):
                z = i * 30; dz = min(26, h - z)
                if dz <= 0: continue
                with f.sheet(cam, z): pass
                e = P_arc(X2 + x, -60, 118, n=44); top, _ = cam.project(np.c_[e, np.full(len(e), z + dz)]); bot, _ = cam.project(np.c_[e, np.full(len(e), z)])
                if i == 0:
                    with f.sheet(cam): f.fill(P_arc(X2 + x + 40 + h * .22, -30 + h * .14, 130 + h * .1), (10, 12, 20), .2 * (1 if x < 0 else q), 24)
                f.fill(bot, mixc(c, (0, 0, 10), .35)); hull = np.concatenate([top[:23], bot[:23][::-1]]); f.fill(np.array([top[0], top[22], bot[22], bot[0]]), mixc(c, (0, 0, 10), .3)); f.fill(hull, mixc(c, (0, 0, 10), .22)); f.fill(top, mixc(c, (255, 255, 255), .16)); f.ink(top, mixc(c, (0, 0, 10), .45), 2, 1, .7, wob=.1)
        for s, x, c, p in (("teaching it", -210, (165, 110, 30), f.p(b3 + .3, .5)), ("letting it think", 210, BLUE, f.p(th - .2, .6))): X, Y, _ = cam.pt(X2 + x, 170, 0); f.text(s, X, Y + 40, 62, c, p=p, halo=.6)
    f.dof(330, 1430, 5, 5)
    if b2 - .1 < f.t < b3 + .1: pass


@shot
def a6_distill(f):
    b1, sm, le = f.at(1), f.cue("small"), f.cue("learns"); go = f.cue("copied.") - .3
    cam = f.cam((0, Cam(-60, -120, 1.12, tilt=52, yaw=-14, roll=-2, cy=40)), (b1, Cam(0, -90, 1.0, tilt=50, yaw=-4, cy=30)), (f.dur, Cam(30, -60, 1.04, tilt=48, yaw=10, roll=1, cy=20)))
    A, B = (-200, -260), (240, 190); lit = f.p(le - .2, 1.2, smooth)
    f.ball(cam, *A, 215, 215 * f.p(-.35, .5, overshoot), BLUE, 1, .35)
    for j in range(9):                                              # lines of its working, pouring down into the small one
        s = j / 8 - .5; t = np.linspace(0, 1, 60); a0 = math.radians(20 + 60 * s); x0, y0 = A[0] + 170 * math.cos(a0), A[1] + 170 * math.sin(a0); x = lerp(x0, B[0] + 20 * s, t) + 110 * s * np.sin(math.pi * t); y = lerp(y0, B[1] - 10, t); z = lerp(210, 90, t) + 190 * np.sin(math.pi * t) * (1 + .5 * abs(s)) + 7 * np.sin(t * 60 + j * 2 - f.t * 9)
        p = f.p(go + j * .07, 1.3, smooth); f.ink3(cam, np.c_[x, y, z], mixc(BLUE, (120, 160, 255), .3 + .5 * abs(s)), 4.5, p, .95, wob=.2, seed=j)
        for k in range(3):
            v = ((f.t - go - .5) * .55 + k / 3 + j * .11) % 1
            if f.t > go + .9: i = int(v * 59); X, Y, S_ = cam.pt(x[i], y[i], z[i]); f.dot(X, Y, 8 * S_, BLUE)
    f.ball(cam, *B, 84 + 6 * lit, (84 + 6 * lit) * f.p(-.1, .5, overshoot), mixc((150, 156, 168), BLUE, lit), 1, .35)
    with f.sheet(cam): f.pulse(*B, le, 90, 900, 1.6, BLUE, 26)
    X, Y, _ = cam.pt(*B, 200); f.text("wait", X + 60, Y - 20, 96, BLUE, p=f.p(le + .4, .5), halo=.7)
    X, Y, _ = cam.pt(B[0], B[1] + 120, 0); f.text("a small model", X - 40, Y + 40, 56, INK, p=f.p(sm - .1, .6), halo=.6); X, Y, _ = cam.pt(A[0], A[1], 470); f.text("a big one", X - 20, Y - 10, 60, INK, p=f.p(.3, .6), halo=.6)
    f.dof(330, 1430, 5, 5)
