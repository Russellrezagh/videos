from shots.cast import *

# Thorndike's cat 12 in box A: seconds to escape, trial by trial (Animal Intelligence)
PAGE_PT = 292.6                                         # width of a page of the 1898 monograph, in PDF points
CAT12 = [160, 30, 90, 60, 15, 28, 20, 30, 22, 11, 15, 20, 12, 10, 14, 10, 8, 8, 5, 10, 8, 6, 6, 7]


def clipping(f, cam, key, box, x, y, w, rot=0.0, z=0.0, hl=None, a=1.0):
    """A piece cut out of a real page. box is in PDF points; hl = {highlight name: progress}, as in f.page."""
    m = f.manifest[key]; u = m["size"][0] / PAGE_PT; x0, y0, x1, y1 = (v * u for v in box); k = w / (x1 - x0); h = (y1 - y0) * k; img = mip_image(ROOT / m["path"]); q = img.width() / m["size"][0]
    if a <= 0: return
    with f.card(cam, x, y, w, h, z, rot, (255, 255, 255), a, .35) as c:
        pt = skia.Paint(AntiAlias=True); pt.setAlphaf(clamp(a)); c.drawImageRect(img, skia.Rect(x0 * q, y0 * q, x1 * q, y1 * q), skia.Rect(-w / 2, -h / 2, w / 2, h / 2), LIN, pt)
        for name, p in (hl or {}).items():
            for bx0, by0, bx1, by1 in m["highlights"][name]:
                if clamp(p) > 0: X0, X1, Y0, Y1 = (bx0 - x0) * k - w / 2 - 5, (bx1 - x0) * k - w / 2 + 5, (by0 - y0) * k - h / 2 - 3, (by1 - y0) * k - h / 2 + 3; c.drawPath(skpath(np.array([(X0, Y0 + 1), (lerp(X0, X1, clamp(p)), Y0), (lerp(X0, X1, clamp(p)), Y1), (X0 + 1, Y1 - 1)]), True), skia.Paint(AntiAlias=True, Color=rgba((255, 158, 40), .72 * a), BlendMode=skia.BlendMode.kMultiply))
    f.credit(m["provenance"]["credit"])


@shot
def a1_box(f):
    old = f.t < 3.0                                     # first his own drawing, then ours
    pull = f.cue("loop.", 4) - .1; drop = pull + .35; fx, fy = 330, 470; look = f.at(1) - .2
    A, Bc, C, E = Cam(0, 40, 1.0, tilt=64, roll=-1.5, yaw=-16, cy=130), Cam(200, 330, 1.2, tilt=60, roll=1.5, yaw=-10, cy=90), Cam(70, 60, 1.62, tilt=66, yaw=-5, cy=330), Cam(20, 240, 1.08, tilt=60, yaw=-14, roll=-1, cy=130)
    cam = f.cam((-.5, A), (look, replace(A, zoom=1.08, yaw=-12)), (look + 1.1, Bc), (f.at(2) - .1, replace(Bc, zoom=1.17)), (f.at(2) + 1.2, C), (f.at(3), replace(C, zoom=1.42, yaw=-9)), (f.at(3) + 1.2, replace(A, zoom=1.3, yaw=-14, cy=190)), (pull - .3, replace(A, zoom=1.5, yaw=-11, cy=250)), (pull + 1.2, E), (f.dur, replace(E, zoom=1.03, yaw=-17)))
    p = f.p(2.0, 1.5, clamp); door = ss(0, 1, (f.t - drop) / .55); door = door + .05 * math.sin((f.t - drop - .55) * 22) * math.exp(-max(0, f.t - drop - .55) * 6) * (f.t > drop + .55)
    lp = ss(0, 1, (f.t - pull) / .25) * (1 - .5 * ss(0, 1, (f.t - pull - .4) / .5))
    with f.sheet(cam):
        f.pulse(0, 190, drop + .3, 80, 1300, 1.8, ORANGE, 30, .5)
        fish(f, fx, fy, 1.25, p=f.p(f.at(1) + .1, 1.0, clamp))
        f.text("fish", fx + 20, fy + 120, 56, ORANGE, p=f.on("fish.", .5))
    crate(f, cam, p=p, door=door, part="back", loop=lp)
    # what the cat is doing: pacing, then scratching, biting, squeezing, then the accident, then out of the door
    t3 = f.at(3); s1, s2, s3 = f.cue("scratches."), f.cue("bites."), f.cue("squeezes"); t = f.t
    x, y, paw, st, hd, flip = -70 + 26 * math.sin(t * .8), 0, .12 + .1 * math.sin(t * 1.3), 0, (0, 4 * math.sin(t * 1.7)), False
    if t > t3 - .5:
        k = ss(t3 - .5, t3, t); x = lerp(x, -30, k)
        paw = max(paw, ss(s1 - .1, s1 + .1, t) * (1 - ss(s2 - .2, s2, t)) * (.62 + .38 * math.sin(t * 21)))
        b = ss(s2 - .1, s2 + .1, t) * (1 - ss(s3 - .2, s3, t)); hd = (hd[0] + b * (22 + 8 * math.sin(t * 17)), hd[1] + b * 26)
        q = ss(s3 - .1, s3 + .3, t) * (1 - ss(pull - .6, pull - .3, t)); x += q * (96 + 6 * math.sin(t * 9)); st = max(st, .5 * q)
    r = ss(pull - .5, pull - .05, t) * (1 - ss(drop + .3, drop + .7, t)); x = lerp(x, 34, r); st = max(st, r); paw = max(paw, r)
    go = ss(drop + .7, drop + 2.0, t); x = lerp(x, 40, go); y = go * 330
    if t > 2.7:
        with f.sheet(cam): f.fill(P_arc(x + 40, y + 24, 105, ry=36), (10, 12, 20), .2 * ss(2.7, 3.2, t), 12)
        def draw():
            with f.upright(cam, x, y + 10): cat(f, .92, paw, hd, st, tail=t * 3, a=ss(2.7, 3.2, t), blink=(t % 3.1) < .1, flip=flip)
        if y < 190: draw()
    crate(f, cam, p=p, door=door, part="front", loop=lp)
    if t > 2.7 and y >= 190: draw()
    if old:
        u = ease_in(clamp((t - 1.95) / .75), 2); c1 = f.cam((0, Cam(0, 30, 1.0, tilt=20, roll=-4)), (2.0, Cam(0, 0, 1.1, tilt=11, roll=-1)), (3.0, Cam(0, 0, 1.12, tilt=11, roll=0)))
        clipping(f, c1, "thorndike_box", (31, 156, 279, 352), 0, 40 - 1700 * u, 930, -1.5 + 9 * u, 6 + 260 * u)
    if f.t < look + .6:
        with f.fade(1 - ss(look, look + .5, f.t)): f.text("New York, 1898", W / 2, 330, 84, INK, p=f.p(2.5, .9))
    a = f.p(f.at(2) + .5, .6) * (1 - ss(f.at(3) - .1, f.at(3) + .3, f.t))
    if a > 0:
        lx, ly, _ = cam.pt(110, -30, 150); f.text("the loop", lx + 150, ly - 40, 60, BLUE, "it", "l", p=a, halo=.8); f.arrow(lx + 140, ly - 52, lx + 60, ly - 10, BLUE, 4, a)
    f.dof(380, 1480, 6, 7)


@shot
def a1_curve(f):
    x0, y0, w, h = -400, 330, 800, 760; fade_t = f.at(2) - .3; paths = f.at(3) - .4
    X = lambda i: x0 + 40 + (w - 60) * i / 23; Y = lambda s: y0 - h * s / 170
    f.credit("Edward L. Thorndike, Animal Intelligence, 1898: cat 12 in box A")
    cam = f.cam((0, Cam(-60, 30, 1.12, tilt=10, roll=-3)), (f.at(1), Cam(0, 40, 1.0, tilt=7, roll=-1.5)), (paths, Cam(20, 40, 1.03, tilt=6, roll=1)), (paths + 1.2, Cam(0, -1140, 1.0, tilt=16, roll=1.5)), (f.dur, Cam(0, -1150, 1.14, tilt=12, roll=-1)))
    with f.sheet(cam):
        f.ink(P_line(x0, y0, x0, y0 - h - 40), INK, 4.5, f.p(.1, .7)); f.ink(P_line(x0, y0, x0 + w + 10, y0), INK, 4.5, f.p(.2, .8))
        f.text("seconds to escape", x0 + 22, y0 - h - 14, 44, INK, align="l", p=f.p(.4, .8)); f.text("attempts", x0 + w, y0 + 58, 44, INK, align="r", p=f.p(.6, .8))
        n = clamp((f.t - .5) / (f.until(1) - .7)) * 24; pts = [(X(i), Y(s)) for i, s in enumerate(CAT12)]
        if n > 1: f.ink(P_poly(pts, 6), BLUE, 6, clamp((n - 1) / 23), 1, wob=.5)
        for i, (x, y) in enumerate(pts):
            a = clamp(n - i); f.dot(x, y, 13 * overshoot(a), BLUE)
            if i in (0, 23) and a > 0: f.text(f"{CAT12[i]} s", x + (24 if i < 23 else 0), y + (4 if i < 23 else -34), 40, GREY, "it", "l" if i < 23 else "c", p=a)
        f.text("a flash of insight?", 90, -330, 72, INK, p=f.p(fade_t, .7)); f.strike(-190, -350, 380, -360, f.on("insight", .45, 2), 7)
        # the moves: many ways out, one that works
        if f.t > paths:
            names = ["claw", "bite", "squeeze", "cry", "pull the loop", "leap", "push"]; fadeout = f.on("fade", 1.2, 3, ease=smooth); st = f.cue("stamped", 4)
            for i, nm in enumerate(names):
                u = (i - 3) / 3; tx, ty = u * 420, -1610 + 70 * abs(u); good = i == 4; dyy = (0, 54, 0, 54, -10, 80, 0)[i]
                P = P_curve([(0, -830), (u * 120, -1010), (tx * .8, -1330), (tx, ty)], 14); g = f.p(paths + .2 + i * .07, .8)
                if good:
                    b = ss(st - .1, st + .5, f.t); f.ink(P, mixc((120, 124, 132), BLUE, max(.25, b)), 5 + 13 * b, g, 1, wob=.6, seed=i)
                    if b > 0:
                        for k in range(3):
                            v = (f.t - st - k * .42) / .8
                            if 0 < v < 1: q = along(P, 1 - v); f.dot(q[0], q[1], 17, ORANGE); f.ring(q[0], q[1], 32, ORANGE, 6, .4, 4)
                    f.text(nm, tx, ty - 34, 64, mixc(INK, BLUE, b), "it" if b < .5 else "itb", p=g)
                else:
                    al = 1 - .82 * fadeout; f.ink(P, (120, 124, 132), 5 - 2.4 * fadeout, g, al, wob=.6, seed=i); f.text(nm, tx, ty - 26 - dyy, 46, INK, p=g, a=al)
            f.dot(0, -830, 18, INK, f.p(paths, .3)); f.pulse(420 / 3, -1590, st + .15, 20, 700, 1.6, ORANGE)
    # his own numbers, marked as each one is plotted, then his own sentence, landing as it is spoken
    if f.t < paths + 1.2:
        d = ease_in(1 - f.p(.05, .45, clamp), 2); clipping(f, cam, "thorndike_times", (12, 357.2, 264, 398.5), 0, -640, 900, 1.2, 4 + 420 * d, {"times1": n / 14, "times2": (n - 14) / 10}, 1 - d)
    b4 = f.at(4) + .15
    if f.t > b4:
        d = ease_in(1 - f.p(b4, .38, clamp), 2); clipping(f, cam, "thorndike_stamped", (14, 315, 268, 347), 0, -1830, 880, -1.6, 4 + 420 * d, {"stamped": f.p(st - .15, .45, clamp)}, 1 - d)
    f.dof(200, 1400, 5, 5)


@shot
def a1_law(f):
    hit = f.cue("more", 2); cam = f.cam((0, Cam(0, 0, 1.25, tilt=48, roll=-2, cy=170)), (f.dur, Cam(0, 0, .92, tilt=60, roll=1.5, yaw=6, cy=170)))
    t0s = [(f.cue("Try"), 26, 2), (hit, 95, 1)]

    def hgt(X, Y):
        r = np.hypot(X, Y); z = 0 * r
        for t0, amp, _ in t0s:
            d = f.t - t0
            if d > 0: fr = 330 * d; z = z + amp * min(1, d * 4) * np.cos((r - fr) / 46) * np.exp(-((r - fr * .62) / (120 + 120 * d)) ** 2) * np.exp(-r / 900) * math.exp(-d * .16)
        return z
    f.terrain(cam, hgt, lambda X, Y, Z: (150, 182, 255, np.clip(Z / 70, 0, .85)), extent=(-1500, -1900, 1500, 1000), n=300, shade=.75, edge=.25)
    P = np.array([(x * 130 + (y % 2) * 65, y * 112) for y in range(-15, 8) for x in range(-11, 12)], float); Z = hgt(P[:, 0], P[:, 1]); q, s = cam.project(np.c_[P, Z + 4])
    for (x, y), k, z in zip(q, s, Z):
        if -10 < x < W + 10 and 480 < y < H + 10: f.dot(x, y, 4.6 * k, (225, 232, 255), .8 * ss(480, 800, y))
    b = f.p(hit, .5); f.ball(cam, 0, 0, 34 + float(hgt(np.array(0.), np.array(0.))) * .9, 34, mixc((120, 150, 235), ORANGE, b), shadow=.4)
    f.dof(760, 1380, 7, 8)
    f.text("the law of effect", W / 2, 420, 76, WHITE, p=f.on("law", .9), a=1 - .0 * b); f.text("do more", W / 2, 560, 122, WHITE, p=f.on("more", .5, 2)); f.text("of what worked", W / 2, 690, 122, L_ORANGE, p=f.on("what", .7, 2))


@shot
def a1_turing(f):
    cam = f.cam((0, Cam(-20, -190, 1.12, tilt=16, roll=3.5)), (f.at(1), Cam(0, 40, 1.03, tilt=10, roll=1.5)), (f.dur, Cam(20, 50, 1.1, tilt=7, roll=-1.5)))
    pain, can, pl, perm = f.cue("pain"), f.cue("cancelled."), f.cue("pleasure"), f.cue("permanent."); g = f.cue("guesses.")
    cols, rows = [-380, -130, 120, 380], [-300, -190, -80, 30, 140, 250]
    with f.sheet(cam):
        f.text("Intelligent Machinery", 0, -430, 74, INK, p=f.on("imagines", .9, 0)); f.text("Alan Turing, 1948", 0, -372, 36, ORANGE, "cap", p=f.on("Turing", .7, 0))
        for i, y in enumerate(rows): f.ink(P_line(-380, y, 380, y), INK, 5 if i in (0, 1) else 3, f.p(.3 + i * .09, .7), seed=i)
        for i, x in enumerate(cols): f.ink(P_line(x, -300, x, 250), INK, 3.5, f.p(.5 + i * .09, .7), seed=20 + i)
        for i, s in enumerate(("situation", "action", "next")): f.text(s, (cols[i] + cols[i + 1]) / 2, -228, 44, INK, p=f.p(.9 + i * .12, .5))
        for i in range(4): f.math(str(i + 1), -255, -118 + i * 110, 52, p=f.p(1.1 + i * .1, .4))
        vals = [("0", "3"), ("1", "4"), ("?", "?"), ("0", "1")]
        for i, (a, b) in enumerate(vals):
            y = -118 + i * 110
            if i == 2: continue
            f.math(a, -5, y, 52, p=f.p(1.5 + i * .1, .4)); f.math(b, 250, y, 52, p=f.p(1.6 + i * .1, .4))
        y = 102; first = f.p(g, .4) * (1 - ss(can + .3, can + .8, f.t)); q = f.p(.0, .1)
        if f.t < g: f.text("?", -5, y, 56, BLUE, p=f.p(1.9, .4)); f.text("?", 250, y, 56, BLUE, p=f.p(2.0, .4))
        if first > 0:
            with f.fade(min(1, first)): f.math("1", -5, y, 54, (120, 140, 190)); f.math("2", 250, y, 54, (120, 140, 190)); f.ink(P_rect(-124, 36, 374, 134), (120, 140, 190), 3, 1, .8, dash=(16, 12))
            f.strike(-90, y - 22, 330, y - 14, f.p(can - .05, .35), 8, a=1 - ss(can + .3, can + .8, f.t))
        s2 = f.p(pl - .5, .4); f.math("0", -5, y, 54, mixc((120, 140, 190), INK, f.p(perm, .4)), p=s2); f.math("5", 250, y, 54, mixc((120, 140, 190), INK, f.p(perm, .4)), p=s2)
        if s2 > 0: f.ink(P_rect(-124, 36, 374, 134), mixc((120, 140, 190), ORANGE, f.p(perm, .3)), 3 + 5 * f.p(perm, .3), 1, s2, dash=(16, 12) if f.t < perm else None)
        f.pulse(130, 85, perm + .05, 100, 900, 1.5, ORANGE)
        f.text("pain", -220, 356, 92, RED, p=f.p(pain, .4), a=1 - .75 * ss(pl - .3, pl, f.t)); f.text("pleasure", 170, 356, 92, ORANGE, p=f.p(pl, .5))
    f.dof(400, 1400, 6, 5)


@shot
def a1_samuel(f):
    cam = f.cam((0, Cam(0, 60, .98, tilt=50, yaw=-24, roll=-1, cy=60)), (f.at(1), Cam(0, 20, 1.06, tilt=48, yaw=-10, cy=40)), (f.dur, Cam(0, -10, .78, tilt=40, yaw=16, roll=1.5, cy=-10)))
    n, s = 8, 100; m = n * s / 2; f.box(cam, -m - 26, -m - 26, m + 26, m + 26, 0, 34, WOOD, top=(232, 214, 184), shadow=.35)
    with f.sheet(cam, 34.5):
        for j in range(n):
            for i in range(n):
                if (i + j) % 2: f.c.drawRect(skia.Rect.MakeXYWH(-m + i * s, -m + j * s, s, s), skia.Paint(AntiAlias=True, Color=rgba((92, 70, 56))))
        f.ink(P_rect(-m, -m, m, m), (70, 50, 40), 3, wob=.4)
    # a scripted game: (piece, from, to, captured)
    pos = {f"b{k}": c for k, c in enumerate([(1, 0), (3, 0), (5, 0), (7, 0), (0, 1), (2, 1), (4, 1), (6, 1), (1, 2), (3, 2), (5, 2), (7, 2)])}; pos |= {f"w{k}": c for k, c in enumerate([(0, 7), (2, 7), (4, 7), (6, 7), (1, 6), (3, 6), (5, 6), (7, 6), (0, 5), (2, 5), (4, 5), (6, 5)])}
    moves = [("w9", (3, 4), None), ("b10", (4, 3), None), ("w10", (5, 4), None), ("b9", (2, 3), None), ("w9", (1, 2), "b9"), ("b4", (2, 3), "w9"), ("w11", (7, 4), None), ("b10", (6, 5), "w10"), ("w7", (5, 4), "b10"), ("b11", (6, 3), None), ("w5", (4, 5), None), ("b7", (5, 2), None), ("w5", (3, 4), None), ("b4", (4, 5), "w5"), ("w6", (3, 4), "b4")]
    t0, dt = .9, (f.dur - 1.6) / len(moves); lift = {}; dead = {}
    for k, (pc, to, cap) in enumerate(moves):
        u = (f.t - t0 - k * dt) / (dt * .62)
        if u <= 0: break
        if cap: dead[cap] = clamp((u - .5) * 2)
        e = ease_io(u); fr = pos[pc]; pos[pc] = (lerp(fr[0], to[0], e), lerp(fr[1], to[1], e)); lift[pc] = math.sin(math.pi * clamp(u)) * (120 if cap else 34)
    order = sorted(pos, key=lambda k: cam.to_view([[pos[k][0] * s - m + 50, pos[k][1] * s - m + 50, 0]])[0, 2], reverse=True)
    for k in order:
        d = dead.get(k, 0)
        if d >= 1: continue
        x, y = pos[k][0] * s - m + 50, pos[k][1] * s - m + 50; z = 34 + lift.get(k, 0) + 260 * d; disc(f, cam, x, y, z, 38, 20, BLUE if k[0] == "w" else INK, a=1 - d)
    f.dof(480, 1420, 6, 7)
    f.text("Arthur Samuel", W / 2, 330, 88, INK, p=f.on("Arthur", .8, 0)); f.text("checkers, on an IBM machine", W / 2, 388, 34, ORANGE, "cap", p=f.on("computer", .8, 0))


def disc(f, cam, x, y, z, r, h, col, a=1.0):
    """A checkers piece."""
    ring = P_arc(x, y, r, 0, 360, 30); lo, _ = cam.project(np.c_[ring, np.full(30, z)]); hi, _ = cam.project(np.c_[ring, np.full(30, z + h)])
    with f.sheet(cam, 34.5):
        o = 6 + (z - 34) * .5; f.fill(P_arc(x + o, y + o * .8, r, 0, 360, 24), (0, 0, 0), .35 * a, 5 + (z - 34) * .1)
    hull = skia.Path(); hull.addPath(skpath(lo, True)); hull.addPath(skpath(np.array([lo[lo[:, 0].argmin()], hi[hi[:, 0].argmin()], hi[hi[:, 0].argmax()], lo[lo[:, 0].argmax()]]), True)); hull.setFillType(skia.PathFillType.kWinding)
    f.c.drawPath(skpath(lo, True), skia.Paint(AntiAlias=True, Color=rgba(mixc(col, (0, 0, 0), .45), a))); f.c.drawPath(skpath(np.array([lo[lo[:, 0].argmin()], hi[hi[:, 0].argmin()], hi[hi[:, 0].argmax()], lo[lo[:, 0].argmax()]]), True), skia.Paint(AntiAlias=True, Color=rgba(mixc(col, (0, 0, 0), .45), a)))
    f.c.drawPath(skpath(hi, True), skia.Paint(AntiAlias=True, Color=rgba(mixc(col, (255, 255, 255), .1), a)))
    inn, _ = cam.project(np.c_[P_arc(x, y, r * .66, 0, 360, 26), np.full(26, z + h)]); f.c.drawPath(skpath(inn, True), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.4, Color=rgba(mixc(col, (255, 255, 255), .42), a)))


@shot
def a1_credit(f):
    n = 40; sp = 118; res = f.cue("result."); q = f.at(1) - .1; L = n * sp
    P = P_curve([(k * sp, 90 * math.sin(k * .55) + 40 * math.sin(k * .23)) for k in range(n)], 6)
    cam = f.cam((0, Cam(120, 0, 1.15, tilt=28, roll=-2)), (res + .2, Cam(L - 330, -20, 1.05, tilt=26, roll=2)), (q + .5, Cam(L - 480, -20, 1.0, tilt=26, roll=2)), (f.at(2), Cam(L * .5, 0, .36, tilt=44, roll=-8, yaw=-34, cy=-80)), (f.dur, Cam(L * .52, 0, .40, tilt=42, roll=-8, yaw=-42, cy=-80)), ease=lambda u: smooth(u))
    b = f.p(res - .15, .5, overshoot); back = f.p(q + .2, 2.6, smooth)
    with f.sheet(cam):
        f.ink(P, (110, 116, 130), 6, clamp(f.t / max(res, .1) * 1.05), 1, wob=.5)
        for k in range(n):
            x, y = along(P, k / (n - 1)); on = clamp((f.t / max(res, .1)) * 1.06 * n - k); lit = ss(0, .08, back * 1.1 - (1 - k / (n - 1)))
            f.dot(x, y, 22 * on, mixc(BLUE, (150, 165, 200), .0)); 
            if lit > 0: f.text("?", x, y - 46 - 24 * lit, 100, ORANGE, "itb", p=lit, a=.95)
            if k in (0, 9, 19, 29) and on > .5: f.text(f"move {k + 1}", x, y + 86, 46, GREY)
        ex, ey = along(P, 1); f.dot(ex + 190, ey, 74 * b, ORANGE)
        if b > .3: f.text("won", ex + 190, ey + 17, 58, WHITE, "itb", p=b)
        f.ink(P_line(ex + 24, ey, ex + 114, ey), (110, 116, 130), 6, b); f.pulse(ex + 190, ey, res, 70, 620, 1.4, ORANGE)
    f.dof(560, 1330, 7, 7)
    f.text("credit assignment", W / 2, 420, 92, ORANGE, p=f.on("credit", .8, 1), halo=.8)


@shot
def a1_loop(f):
    act, ans, rew = f.cue("acts."), f.cue("answers."), f.cue("reward", 1); pol = f.at(3) - .15; dim = 1 - .8 * ss(pol, pol + .6, f.t)
    cam = f.cam((0, Cam(0, -330, 1.25, tilt=14, roll=-3)), (act - .4, Cam(0, -300, 1.2, tilt=12, roll=-3)), (act + .9, Cam(0, 20, 1.0, tilt=12, roll=-1)), (pol - .2, Cam(0, 20, 1.06, tilt=8, roll=1.5)), (pol + .9, Cam(0, -330, 1.75, tilt=3, roll=-1)), (f.dur, Cam(0, -335, 1.86, tilt=3, roll=0)))
    with f.sheet(cam):
        with f.fade(dim):
            f.text("Barto & Sutton", 0, -640, 78, INK, p=f.on("Barto", .8, 0)); f.text("reinforcement learning, 1980s", 0, -588, 33, ORANGE, "cap", p=f.p(f.cue("eighties,") + .6, .8))
            wv = P_curve([(-190, 250), (-120, 200), (0, 232), (130, 196), (200, 262), (178, 340), (60, 380), (-90, 366), (-200, 330), (-190, 250)], 12); f.ink(wv, INK, 5.5, f.p(ans - .6, .9)); f.text("the world", 0, 306, 58, INK, p=f.p(ans - .2, .6))
            f.arrow(210, -290, 260, 220, BLUE, 7, f.p(act + .1, .7), 26, bend=-.33); f.text("action", 372, -30, 62, BLUE, "it", "c", p=f.p(act + .2, .5), halo=1)
            f.arrow(-240, 230, -205, -290, INK, 5, f.p(ans, .7), 22, bend=-.30); f.text("state", -372, -30, 58, INK, p=f.p(ans + .2, .5), halo=1)
            rp = P_curve([(-120, 180), (-150, 0), (-130, -150), (-90, -250)], 14); f.ink(rp, ORANGE, 8, f.p(rew, .6), 1, wob=.5); f.ink(P_poly([(-116, -218), (-104, -196 - 40), (-78, -210)], 6), ORANGE, 8, f.p(rew + .5, .2), wob=.2); f.text("reward", -20, 20, 62, ORANGE, p=f.p(rew + .1, .5))
            if f.t > rew + .5:
                for k in range(2):
                    v = ((f.t - rew - .5) * .62 + k * .5) % 1; q = along(rp, v); f.dot(q[0], q[1], 17, ORANGE); f.ring(q[0], q[1], 30, ORANGE, 6, .35 * (1 - v), 4)
        g = f.p(.5, 1.1); f.ink(P_arc(0, -330, 178, -90, 270, 60), BLUE, 7, g)
        if f.t < pol: f.text("agent", 0, -312, 66, BLUE, p=f.p(act - .2, .5), a=1 - ss(pol - .2, pol, f.t))
        else:
            f.text("the", 0, -388, 58, INK, p=f.p(pol, .4)); f.text("policy", 0, -300, 116, BLUE, p=f.p(pol + .15, .6))
        f.pulse(0, -330, pol + .2, 180, 900, 1.7, BLUE)
    f.dof(420, 1420, 6, 6)


def board_tile(f, cam, x, y, z, kind, a=1.0, rot=0.0, s=300):
    with f.card(cam, x, y, s, s, z, rot, (250, 249, 244), a, .34, 12):
        c = f.c; h = s / 2
        if kind == "bg":
            f.ink(P_rect(-h + 18, -h + 18, h - 18, h - 18), WOOD, 5, wob=.4)
            for i in range(12):
                u = -h + 26 + (i % 6) * (s - 52) / 6 + (4 if i % 6 > 2 else 0); w = (s - 60) / 6; top = i < 6; y0 = -h + 22 if top else h - 22; f.fill([(u, y0), (u + w, y0), (u + w / 2, y0 + (100 if top else -100))], BLUE if i % 2 else (190, 170, 140), .9)
            for (u, v) in ((-112, -108), (-112, -82), (-112, -56), (62, 108), (62, 82), (24, -108), (-30, 108), (-30, 82), (-30, 56)): f.dot(u, v, 14, INK); f.ink(P_arc(u, v, 9, n=14), (150, 150, 150), 1.6, wob=0)
        elif kind == "atari":
            c.drawRect(skia.Rect(-h + 18, -h + 18, h - 18, h - 18), skia.Paint(Color=rgba((18, 20, 28)))); cols = [(208, 60, 50), (222, 104, 18), (230, 170, 40), (28, 138, 92), (43, 94, 221)]
            bx, by = -80 + 170 * abs(((f.t * .55) % 2) - 1), 20 + 80 * abs(((f.t * .8) % 2) - 1)
            for r in range(5):
                for k in range(8):
                    if (r * 8 + k) * 7 % 11 < 11 - 3 * (f.t > 1.2 + (r + k) * .1): c.drawRect(skia.Rect.MakeXYWH(-h + 24 + k * 31.8, -h + 40 + r * 17, 29, 13), skia.Paint(Color=rgba(cols[r])))
            c.drawRect(skia.Rect.MakeXYWH(bx - 26, h - 40, 52, 9), skia.Paint(Color=rgba((230, 230, 230)))); c.drawRect(skia.Rect.MakeXYWH(bx, by, 9, 9), skia.Paint(Color=rgba((240, 240, 240))))
        else:
            c.drawRect(skia.Rect(-h + 12, -h + 12, h - 12, h - 12), skia.Paint(Color=rgba((226, 186, 120)))); g = (s - 60) / 8
            for i in range(9): f.ink(P_line(-h + 30 + i * g, -h + 30, -h + 30 + i * g, h - 30), (80, 56, 30), 2, wob=.2); f.ink(P_line(-h + 30, -h + 30 + i * g, h - 30, -h + 30 + i * g), (80, 56, 30), 2, wob=.2)
            for i, (u, v) in enumerate([(2, 2), (6, 2), (2, 6), (6, 5), (3, 2), (5, 6), (4, 4), (6, 6), (3, 5), (5, 2)]): f.dot(-h + 30 + u * g, -h + 30 + v * g, 14, INK if i % 2 else (250, 250, 248)); 


@shot
def a1_games(f):
    cam = f.cam((0, Cam(0, 250, .95, tilt=36, roll=-4, yaw=8, cy=-60)), (f.dur, Cam(0, 60, 1.02, tilt=32, roll=3, yaw=-6, cy=-60)))
    rng = np.random.default_rng(4); dim = (1 - .88 * f.p(f.at(1) - .4, .8, smooth)) * (1 - f.p(f.at(2) - .5, .45, smooth))
    if f.t < f.at(2):
        with f.fade(dim):                  # game after game after game
            for k in range(77):
                u = overshoot((f.t - .15 - k * .024) / .3)
                if u <= 0: continue
                x, y = (k % 7 - 3) * 150, (k // 7 - 5) * 150; res = rng.random() < .3 + .55 * k / 77
                with f.card(cam, x, y, 118 * u, 118 * u, 2, rng.normal() * 4, shadow=.22, thick=4): f.dot(0, 0, 21, BLUE if res else (178, 184, 196))
    for k, (nm, kind, yr, x, y, r) in enumerate((("Backgammon", "bg", "TD-Gammon, 1992", -235, -430, -5), ("Atari", "atari", "DQN, 2013", 220, -40, 4), ("Go", "go", "AlphaGo, 2016", -220, 350, -3))):
        t0 = f.at(k + 1) - .35; u = (f.t - t0) / .55
        if u <= 0: continue
        e = ease_in(clamp(u), 2); z = 1700 * (1 - e) + (26 * abs(math.sin((u - 1) * 7)) * math.exp(-(u - 1) * 5) if u > 1 else 0)
        board_tile(f, cam, x, y, z, kind, clamp(u * 3), r - 20 * (1 - e), 340)
        with f.sheet(cam):
            sx = 175 if x < 0 else -210; f.text(nm, sx, y - 10, (62, 84, 100)[k], BLUE, "it", "c", p=f.p(t0 + .3, .5)); f.text(yr, sx, y + 40, 30, ORANGE, "cap", "c", p=f.p(t0 + .5, .5)); f.pulse(x, y, t0 + .5, 160, 620, 1.1, BLUE, 16, .3)
    f.dof(470, 1420, 7, 6)


@shot
def a1_move37(f):
    stones = json.loads((ROOT / "assets/move37.json").read_text())["position"]
    land = f.cue("move", 0) + .1; mx, my = 14, 9          # shoulder hit on the fifth line, fifth from the right edge
    n, g = 19, 62; m = 9 * g; X = lambda i: -m + i * g
    cam = f.cam((0, Cam(0, 60, .74, tilt=54, yaw=-20, cy=40)), (land, Cam(X(mx) * .6, X(my) * .6, 1.12, tilt=50, yaw=-6, cy=130)), (f.at(1) + .6, Cam(X(mx) * .8, X(my) * .8, 1.3, tilt=50, yaw=4, roll=2, cy=170)), (f.dur, Cam(X(mx) * .8, X(my) * .8, 1.6, tilt=52, yaw=14, roll=2, cy=170)))
    f.box(cam, -m - 48, -m - 48, m + 48, m + 48, 0, 46, (196, 146, 82), top=(228, 188, 122), shadow=.35)
    d = f.t - land; wave = lambda x, y: 0.0 if d < 0 else 26 * math.cos((math.hypot(x - X(mx), y - X(my)) - 420 * d) / 40) * math.exp(-((math.hypot(x - X(mx), y - X(my)) - 420 * d) / 120) ** 2) * math.exp(-d * 1.1)
    with f.sheet(cam, 46.5):
        for i in range(n): f.ink(P_line(X(i), -m, X(i), m), (78, 54, 28), 2.2, f.p(-.2, .6), wob=.2, seed=i); f.ink(P_line(-m, X(i), m, X(i)), (78, 54, 28), 2.2, f.p(-.2, .6), wob=.2, seed=40 + i)
        for i in (3, 9, 15):
            for j in (3, 9, 15): f.dot(X(i), X(j), 6, (78, 54, 28))
        f.pulse(X(mx), X(my), land, 30, 800, 1.7, BLUE, 26, .7)
    todo = [(c, x, y, 0) for c, x, y in stones] + ([("*", mx, my, 1)] if f.t > land - .5 else [])
    for c, x, y, hot in sorted(todo, key=lambda s: -cam.to_view([[X(s[1]), X(s[2]), 46]])[0, 2]):
        z = 46 + (0 if hot else wave(X(x), X(y)))
        if hot: z += 420 * (1 - ease_in(clamp((f.t - land + .5) / .5), 2))
        stone(f, cam, X(x), X(y), z, 28, c, clamp((f.t - land + .5) * 6) if hot else 1)
    if f.t > land:
        x, y, _ = cam.pt(X(mx), X(my), 60); f.text("37", x, y + 14, 44 * cam.zoom ** .5, WHITE, "itb", p=f.p(land + .1, .3))
    f.dof(760, 1380, 6, 7)
    f.text("1 in 10,000", W / 2, 420, 150, ORANGE, p=f.on("one", .6, 1))
    f.text("AlphaGo – Lee Sedol", W / 2, 330, 80, INK, p=f.on("Lee", .8, 0), a=1 - f.p(f.at(1) - .2, .4)); f.text("Seoul, 10 March 2016. Game two", W / 2, 386, 32, ORANGE, "cap", p=f.on("Sedol,", .8, 0), a=1 - f.p(f.at(1) - .2, .4))


def stone(f, cam, x, y, z, r, c, a=1.0):
    top = {"B": (30, 31, 36), "W": (250, 250, 248), "*": BLUE}[c]
    with f.sheet(cam, 46.5): o = 7 + (z - 46) * .5; f.fill(P_arc(x + o, y + o * .8, r, 0, 360, 20), (40, 20, 0), .4 * a, 4 + abs(z - 46) * .08)
    q, s = cam.project(np.c_[P_arc(x, y, r, 0, 360, 26), np.full(26, z + 8)]); b = skpath(q, True).getBounds(); cx, cy, R = b.centerX() - b.width() * .18, b.centerY() - b.height() * .22, b.width() * .7
    e = skpath(np.r_[q, q + [0, 6 * s.mean()]], True)
    lo = q + [0, 9 * float(s.mean())]; f.fill(lo, mixc(top, (0, 0, 0), .35), a)
    f.c.drawPath(skpath(q, True), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(cx, cy), R, [rgba(mixc(top, (255, 255, 255), .5 if c != "W" else 1), a), rgba(top, a), rgba(mixc(top, (0, 0, 0), .22), a)], [0, .5, 1])))
