from shots.cast import *


def die(f, cam, x, y, z, s, rx, ry, rz, col=(250, 250, 246), pip=INK, a=1.0, shadow=.3):
    """A tumbling die, centre at height z, side s, angles in radians."""
    with f.sheet(cam):
        o = z * .5; f.fill(P_arc(x + o, y + o * .8, s * .62, 0, 360, 24), (10, 12, 20), shadow * a, 6 + z * .07)
    c, n = np.cos, np.sin; X = np.array([[1, 0, 0], [0, c(rx), -n(rx)], [0, n(rx), c(rx)]]); Y = np.array([[c(ry), 0, n(ry)], [0, 1, 0], [-n(ry), 0, c(ry)]]); Zm = np.array([[c(rz), -n(rz), 0], [n(rz), c(rz), 0], [0, 0, 1]]); R = Zm @ Y @ X; h = s / 2; O = np.array([x, y, z])
    faces = [((0, 0, 1), (1, 0, 0), (0, 1, 0), 1), ((0, 0, -1), (1, 0, 0), (0, -1, 0), 6), ((1, 0, 0), (0, 1, 0), (0, 0, 1), 3), ((-1, 0, 0), (0, -1, 0), (0, 0, 1), 4), ((0, 1, 0), (-1, 0, 0), (0, 0, 1), 2), ((0, -1, 0), (1, 0, 0), (0, 0, 1), 5)]
    P = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    eye = np.array([cam.x, cam.y, 0]) + (np.array([0, 0, -cam.D / cam.zoom]) @ cam.R()) * np.array([1, 1, -1]); L = np.array([-.45, -.55, .75]); L = L / np.linalg.norm(L)
    for nrm, u, v, k in faces:
        N, U, V = R @ nrm, R @ u, R @ v; cen = O + N * h
        if N @ (eye - cen) <= 0: continue
        q, _ = cam.project([cen + (a_ * U + b_ * V) * h for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); sh = .66 + .38 * max(0, N @ L)
        path = skpath(q, True); f.c.drawPath(path, skia.Paint(AntiAlias=True, Color=rgba([min(255, v_ * sh) for v_ in col], a), PathEffect=skia.CornerPathEffect.Make(s * .12)))
        f.c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=rgba((90, 92, 98), a * .7), PathEffect=skia.CornerPathEffect.Make(s * .12)))
        for pu, pv in P[k]:
            t = np.linspace(0, 2 * np.pi, 18); C = cen + (pu * U + pv * V) * h * .52; ring = C + (np.cos(t)[:, None] * U + np.sin(t)[:, None] * V) * h * (.17 if k > 1 else .24); qq, _ = cam.project(ring); f.fill(qq, RED if k == 1 else pip, a)


def tumble(f, cam, x, y, s, t0, d=1.1, h=420, spin=(9.4, 7.1, 3.0), final=(0, 0, .3), dx=-300, **kw):
    """Throws a die that lands on (x, y) at t0 + d and rests with angles `final`."""
    u = (f.t - t0) / d
    if u <= 0: return
    e = clamp(u); b = [(0, .52, h), (.52, .82, h * .22), (.82, 1.0, h * .05)]; z = 0
    for a0, a1, hh in b:
        if a0 <= e < a1: v = (e - a0) / (a1 - a0); z = hh * (1 - (2 * v - 1) ** 2) if a0 else hh * (1 - v * v)
    r = (1 - ease_out(e, 2)); die(f, cam, x + dx * r, y - dx * .4 * r, s / 2 + z, s, final[0] + spin[0] * r, final[1] + spin[1] * r, final[2] + spin[2] * r, **kw)


@shot
def a3_dials(f):
    th = f.cue("theta.") - .1; nd = f.at(2)
    cam = f.cam((0, Cam(-120, 120, 1.7, tilt=30, roll=-5, yaw=6)), (th, Cam(0, 40, 1.05, tilt=36, roll=-2, yaw=2, cy=40)), (nd, Cam(0, 0, .98, tilt=40, yaw=-3, cy=60)), (f.dur, Cam(0, -60, .86, tilt=52, roll=2, yaw=-10, cy=120)))
    xs, ys = np.arange(-9, 10) * 128, np.arange(-14, 8) * 118; P = np.array([(x, y) for y in ys for x in xs], float); q, s = cam.project(P); fo = font("cap", 28)
    grow = f.t * 2600 + 100; push = ((f.t - nd - .15) % 1.25) * 1250 if f.t > nd + .15 else -1
    for i, ((x, y), (sx, sy), k) in enumerate(zip(P, q, s)):
        if not (-60 < sx < W + 60 and 150 < sy < H + 60): continue
        r = math.hypot(x, y - 100); a = ss(0, 260, grow - r) * ss(170, 620, sy)
        if a <= 0: continue
        wave = math.exp(-((r - push) / 150) ** 2) * ss(1500, 700, push) if push > 0 else 0; v = .9 * float(noise1(i * 7.77, 5)) + .06 * float(noise1(f.t * 1.4 + i, 9)) + (.12 * float(noise1(i * 3.3 + 40 * int((f.t - nd) / 1.25), 8)) * ss(0, 200, push - r) if push > 0 else 0)
        f.dot(sx, sy, (4.5 + 9 * wave) * k, mixc(INK, ORANGE, wave), a)
        f.c.save(); f.c.translate(sx, sy); f.c.scale(k, k); str_ = f"{v:+.3f}".replace("-", "−"); f.c.drawString(str_, -text_w("cap", 28, str_) / 2, -16 - 14 * wave, fo, skia.Paint(AntiAlias=True, Color=rgba(mixc(mixc(BLUE, GREY, .35 + .5 * abs(v)), ORANGE, wave), a))); f.c.restore()
    f.dof(620, 1300, 6, 8)
    p = f.p(th, .7)
    if p > 0:
        g = skia.GradientShader.MakeLinear([skia.Point(0, 470), skia.Point(0, 800)], [rgba((240, 241, 238), .97 * p), rgba((240, 241, 238), 0)]); f.c.drawRect(skia.Rect(0, 0, W, 800), skia.Paint(Shader=g))
        mark_y = 520; f.math(r"\theta", W / 2 - 150, mark_y, 330, BLUE, p=p); f.text("all the numbers", W / 2 + 160, mark_y - 90, 56, INK, p=f.p(th + .3, .6)); f.text("at once", W / 2 + 160, mark_y - 28, 56, INK, p=f.p(th + .5, .5))


HILLS = [(330, -520, 330, 300), (-420, -330, 250, 150), (-520, 330, 300, 70), (560, 160, 260, 95), (-640, -760, 300, 170)]


def land(X, Y, k=1.0):
    return k * sum(h * np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / (2 * (s * .62) ** 2))) for x, y, s, h in HILLS)


def grad(x, y, e=2.0):
    return (land(x + e, y) - land(x - e, y)) / (2 * e), (land(x, y + e) - land(x, y - e)) / (2 * e)


@lru_cache(1)
def climb():
    """Real gradient ascent on the landscape, from the fog to the summit."""
    x, y = 60.0, 60.0; out = [(x, y)]
    for _ in range(90):
        gx, gy = grad(x, y); n = math.hypot(gx, gy) + 1e-6; x += 14 * gx / n; y += 14 * gy / n; out.append((x, y))
        if n < .12 and land(x, y) > 250: break
    return np.array(out)


@shot
def a3_hill(f):
    rise = f.p(.1, 1.8, ease_io); g = f.at(4) - .1; fog = f.p(f.at(3), 1.2, smooth) * (1 - .55 * f.p(g, 1.2, smooth)); path = climb(); x0, y0 = path[0]
    cam = f.cam((0, Cam(0, -60, .78, tilt=58, yaw=-22, cy=190)), (f.at(2), Cam(60, -80, .92, tilt=60, yaw=-10, cy=190)), (f.at(3), Cam(20, 60, 1.05, tilt=61, yaw=0, cy=170)), (g, Cam(70, -20, 1.3, tilt=60, yaw=8, cy=150)), (f.dur, Cam(230, -260, 1.0, tilt=58, yaw=22, cy=230)))
    def tint(X, Y, Z):
        t = np.clip(Z / 300, 0, 1); lines = np.exp(-((np.mod(Z / 26 + .5, 1) - .5) / .06) ** 2) * (Z > 8) * .35 * ss(f.at(2) - .2, f.at(2) + .8, f.t); w = np.clip((t - .42) / .5, 0, 1)
        return 120 + 135 * w, 158 + 22 * w, 255 - 160 * w, np.clip(t * .75 + lines, 0, .92)
    f.terrain(cam, lambda X, Y: land(X, Y, rise), tint, extent=(-1400, -1700, 1400, 900), n=340, shade=.8, ao=.6, grid=116, grid_a=.22, edge=.22, haze=.7)
    u = ease_io((f.t - g - .75) / max(f.dur - g - .9, .5)); bx, by = along(path, u * .98); bz = float(land(bx, by, rise))
    if f.t > f.at(1) - .2:
        a = f.p(f.at(1) - .1, .5, overshoot)
        if u > 0: tr = trim(path, 0, u * .98); f.ink3(cam, np.c_[tr, land(tr[:, 0], tr[:, 1]) + 5], L_ORANGE, 6, wob=.2)
        f.ball(cam, bx, by, bz + 20 * a, 22 * a, (235, 240, 255), shadow=.0)
        h = f.on("height", .8, 2)
        if h > 0 and u < .5:
            f.ink3(cam, [(330, -520, 0), (330, -520, 300 * h)], L_ORANGE, 5, 1, 1 - ss(f.at(3) - .2, f.at(3) + .3, f.t)); x, y, _ = cam.pt(330, -520, 330 * h); f.text("average reward", x - 20, y - 26, 58, L_ORANGE, p=h, a=1 - ss(f.at(3) - .2, f.at(3) + .3, f.t))
        gx, gy = grad(bx, by); n = math.hypot(gx, gy) + 1e-6; q = f.p(g + .1, .6) * (1 - ss(.72, .92, u))
        if q > .02:
            L = 170 * q; dx, dy = gx / n, gy / n; P = np.array([(bx + dx * L * v, by + dy * L * v, float(land(bx + dx * L * v, by + dy * L * v)) + 26) for v in np.linspace(.12, 1, 12)]); f.ink3(cam, P, L_ORANGE, 9, wob=.2)
            (ex, ey), (px, py) = cam.project(P[-1:])[0][0], cam.project(P[-3:-2])[0][0]; an = math.atan2(ey - py, ex - px)
            for s in (1, -1): f.ink(P_line(ex, ey, ex - 30 * math.cos(an + s * .5), ey - 30 * math.sin(an + s * .5), 6), L_ORANGE, 9, wob=.1)
    if fog > 0:
        for k in range(7):
            y = 560 + k * 118; x = W / 2 + 420 * float(noise1(f.t * .16 + k * 5.1, 3)); pt = skia.Paint(Color=rgba((150, 172, 225), .30 * fog)); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 70)); f.c.drawOval(skia.Rect.MakeXYWH(x - 620, y - 60, 1240, 130), pt)
        f.ball(cam, bx, by, bz + 20, 22, (240, 244, 255), shadow=0)
    f.dof(640, 1380, 6, 7)
    f.text("the steepest", W / 2, 430, 118, WHITE, p=f.p(g + .1, .7)); f.text("way up", W / 2, 555, 118, L_ORANGE, p=f.p(g + .4, .6))


@shot
def a3_problem(f):
    d = f.cue("dice."); sl = f.at(2); nud = f.at(3); jm = f.cue("jumps.")
    cam = f.cam((0, Cam(0, 110, 1.05, tilt=16, roll=-3)), (d, Cam(0, 30, 1.0, tilt=14, roll=1)), (nud, Cam(20, 90, 1.02, tilt=9, roll=-1)), (f.dur, Cam(30, 80, 1.08, tilt=7, roll=1)))
    r = np.random.default_rng(12); st = np.repeat([0, 1, 0, 0, 1, 0, 1, 1, 0, 1], 1); xs = -400 + np.r_[0, np.cumsum(np.array([90, 60, 110, 40, 95, 70, 55, 120, 60, 100]))]; Y = lambda v: 330 - 270 * v; k = 0
    with f.sheet(cam):
        f.ink(P_line(-420, 380, 420, 380), INK, 4.5, f.p(.0, .7)); f.ink(P_line(-420, 380, -420, -20), INK, 4.5, f.p(.1, .6)); f.math(r"\theta", 410, 440, 58, BLUE, p=f.p(.4, .4)); f.text("score", -400, -36, 50, ORANGE, align="l", p=f.p(.4, .5))
        smoothc = P_curve([(-410, 330), (-250, 300), (-60, 190), (120, 70), (300, 40), (400, 50)], 14); kill = f.p(d - .1, .5, smooth); f.ink(smoothc, ORANGE, 6, f.p(.3, .9), 1 - kill)
        for i, v in enumerate(st):
            p = f.p(d + i * .045, .25)
            f.ink(P_line(xs[i], Y(v), xs[i + 1], Y(v), 8), ORANGE, 7, p, wob=.4, seed=i)
            if i and st[i] != st[i - 1]: f.ink(P_line(xs[i], Y(st[i - 1]), xs[i], Y(v), 6), (205, 178, 158), 2.6, p, .9, wob=.2, dash=(9, 9))
        q = f.p(sl + .15, .6)
        if q > 0:
            x = (xs[4] + xs[5]) / 2; y = Y(1); w = 1 - ss(nud - .1, nud + .3, f.t); f.ink(P_line(x - 170, y - 14, x + 170, y - 14), INK, 4, q, w); f.text("slope = 0", x + 20, y - 52, 62, INK, p=q, a=w); f.strike(x - 130, y - 66, x + 160, y - 80, f.on("no", .4, 2), 7, a=w)
        if f.t > nud - .3:
            t = f.t - nud + .3; x = xs[4] + 48 + 62 * math.sin(t * 1.9) + 40 * math.sin(t * 3.1) + 60 * ss(1, 3.5, t); i = int(np.searchsorted(xs, x) - 1); i = max(0, min(9, i)); y = Y(st[i]); a = f.p(nud - .3, .3)
            f.ink(P_line(x, 380, x, y, 10), BLUE, 3, 1, .6 * a, dash=(12, 10), wob=.1); f.dot(x, 380, 15, BLUE, a); f.dot(x, y, 19, GREEN if st[i] else RED, a); f.text("right" if st[i] else "wrong", x + 30, y - 24, 48, GREEN if st[i] else RED, align="l", a=a)
    for i, (x, y, dt, fin) in enumerate(((-190, -300, 0, (0, 0, .35)), (60, -380, .12, (math.pi / 2, 0, .1)), (250, -260, .22, (0, math.pi / 2, .7)))):
        tumble(f, cam, x, y, 128, d - .85 + dt, 1.25, 520, final=fin, dx=-420)
    f.dof(330, 1420, 4, 5)


PG = r"\class{J}{\nabla_\theta J}\;\class{q}{=}\;\class{E}{\mathbb{E}}\,\class{E}{\big[}\;\class{R}{R}\;\class{g}{\nabla_\theta \log \pi_\theta(a\mid s)}\;\class{E}{\big]}"


@shot
def a3_trick(f):
    w = f.cue("Ronald"); r0 = f.cue("reward", 1); o0 = f.cue("odds", 2); t3, t4, t5, t6 = f.at(3), f.at(4), f.at(5), f.at(6); gr = f.cue("gradient.", 5)
    cam = f.cam((0, Cam(0, -200, 1.1, tilt=15, roll=-4)), (f.at(1), Cam(0, -60, 1.04, tilt=11, roll=-2)), (t3 - .3, Cam(0, -40, 1.1, tilt=10, roll=-.5)), (t3 + .5, Cam(185, -10, 1.45, tilt=8, roll=1)), (t4 - .2, Cam(175, -10, 1.5, tilt=8, roll=.5)), (t4 + .6, Cam(70, -10, 1.32, tilt=7, roll=-1)), (t5 + .6, Cam(0, 0, 1.0, tilt=6, roll=-1.5)), (f.dur, Cam(0, 20, 1.06, tilt=5, roll=1)))
    out = 1 - f.p(t3 - .35, .4, smooth); sz = 71
    with f.sheet(cam):
        h = 1 - .8 * f.p(t3, .5, smooth); f.text("Ronald J. Williams, 1992", 0, -430, 70, INK, p=f.p(-.1, w + .9), a=h); f.text("“Simple statistical gradient-following algorithms”", 0, -382, 28, ORANGE, "cap", p=f.p(w + .6, 1.0), a=h)
        if out > 0:
            f.math(r"\nabla_\theta\,R\;\;?", -10, -90, 150, ORANGE, p=f.p(f.at(1) + .1, .6), a=out * (1 - .55 * f.p(o0 - .3, .4))); f.strike(-230, -130, 210, -146, f.p(r0 + .1, .35), 9, a=out); f.math(r"\nabla_\theta\log\pi_\theta", -10, 180, 150, BLUE, p=f.p(o0 - .35, .7), a=out)
        if f.t > t3 - .2:
            parts = {"g": f.p(t3 - .1, 1.1), "R": f.p(f.cue("score.", 4) - .3, .5), "E": f.p(f.cue("Average", 5), .5), "J": f.p(gr - .5, .6), "q": f.p(gr - .6, .3)}
            f.math(PG, 0, 20, sz, INK, parts=parts, cols={"g": BLUE, "R": ORANGE, "J": INK})
            b = tex_part_box(PG, "g", sz); f.brace(b[0], b[2], 66, BLUE, "makes this answer more likely", f.on("likely.", .6, 3, lead=.5), 40)
            b = tex_part_box(PG, "R", sz); x = (b[0] + b[2]) / 2; p = f.p(f.cue("score.", 4), .5); f.arrow(x, -160, x, -58, ORANGE, 4.5, p, 18); f.text("the score", x, -182, 48, ORANGE, p=p)
            b = tex_part_box(PG, "E", sz); f.text("average", b[0] + 10, -78, 44, INK, p=f.on("tries,", .5, 5, lead=.5)); b = tex_part_box(PG, "J", sz); f.text("uphill", (b[0] + b[2]) / 2, 100, 48, INK, p=f.p(gr - .1, .5))
            f.pulse(0, 0, t6 + .3, 200, 1000, 1.8, BLUE); f.text("the policy gradient", 0, 330, 104, BLUE, p=f.on("policy", .8, 6))
    f.dof(330, 1420, 5, 5)


@shot
def a3_walk(f):
    F = forest(5, 6, 250, 190, 14, 470); xs = sorted(F.top, key=lambda i: F.nodes[i][0]); lo, hi = F.nodes[xs[0]][0], F.nodes[xs[-1]][0]; pick = [F.leaf_near(lerp(lo, hi, v)) for v in (0, .27, .52, .77, 1)]; good = [0, 1, 0, 1, 0]
    s0, sc, gd, bd, ag, cb = f.cue("Sample"), f.cue("Score"), f.at(2), f.at(3), f.at(4), f.at(5)
    cam = f.cam((0, Cam(0, -700, .74, tilt=30, roll=-3, cy=-130)), (gd, Cam(20, -740, .74, tilt=26, roll=1, cy=-130)), (cb - .4, Cam(0, -730, .73, tilt=28, roll=2.5, cy=-120)), (cb + 1.6, Cam(0, -160, 1.02, tilt=50, roll=-1, cy=60)), (f.dur, Cam(0, -150, 1.1, tilt=52, roll=-1.5, yaw=-5, cy=70)))
    rounds = ease_in((f.t - ag) / max(cb - ag, .1), 1.6) * 14 if f.t > ag else 0; gain = (f.p(gd + .4, 1.2) + rounds * .28); loss = f.p(bd + .4, 1.2) + rounds * .3; wt = {}
    for j, leaf in enumerate(pick):
        p = f.p(s0 + j * .13, 1.0, smooth)
        for i in F.chain(leaf):
            if clamp(p * 7 - F.layer[i] + 1) <= 0: continue
            if good[j]: g = min(gain, 4); wt[i] = (6 + 4.2 * g, mixc(BLUE, (20, 60, 190), min(1, g / 3)), 1)
            elif i not in wt: wt[i] = (max(1.2, 6 - 2.2 * loss), mixc(BLUE, (175, 180, 190), min(1, loss * .8)), max(.3, 1 - .35 * loss))
    with f.sheet(cam):
        F.draw(f, cam, a=.38, grow=f.p(-.3, 1.0, clamp), weight={i: v for i, v in wt.items()})
        for j, leaf in enumerate(pick):
            x, y = F.nodes[leaf]; p = f.p(sc + .1 + j * .12, .4, overshoot); c = ORANGE if good[j] else RED
            if p > 0: f.dot(x, y - 40, 46 * p, c); f.math("+1" if good[j] else "-1", x, y - 24, 48 * max(p, .01), WHITE)
            P = F.polyline(leaf)
            for k in range(int(rounds) + 2):
                t0 = (gd if good[j] else bd) + .25 if k == 0 else ag + (cb - ag) * ((k - .5) / 14) ** (1 / 1.6); v = (f.t - t0) / (1.2 if k == 0 else .55)
                if 0 < v < 1 and (k or True): q = along(P, 1 - v); f.dot(q[0], q[1], 17, c); f.ring(q[0], q[1], 34, c, 7, .45, 4)
    if f.t > cb - .3:
        cam2 = replace(cam, x=cam.x, y=cam.y - 90); p = f.p(cb, 1.2, clamp); k = f.p(cb, .5); cc = replace(cam, x=-60 / .62 * .62, y=(cam.y - 130) / .62 * .62, zoom=cam.zoom * .62)
        crate(f, cc, 0, 60, p, 1.0, "back")
        if k > .2:
            with f.upright(cc, 20, 70): cat(f, .92 * k, tail=f.t * 3, blink=(f.t % 2.7) < .1)
        crate(f, cc, 0, 60, p, 1.0, "front"); 
        with f.sheet(cc): f.pulse(0, 60, f.cue("calculus."), 80, 1200, 1.6, ORANGE)
    f.dof(330, 1420, 5, 6)
    if rounds > 0 and f.t < cb: f.text("× " + f"{int(10 ** (min(rounds, 14) / 14 * 6)):,}", W / 2, 300, 92, INK, a=1 - f.p(cb - .4, .4, smooth))


@shot
def a3_softmax(f):
    one, up, dn, big = f.cue("one", 1), f.cue("Up", 3), f.cue("pushed", 4), f.cue("bigger", 5); set_ = up + .2; lt = f.cue("land")
    P0 = np.array([.5, .3, .2]); g = np.array([-.5, -.3, .8]); q = f.p(big - .6, 1.4, ease_io); lg = np.log(P0) + g * q; pr = np.exp(lg) / np.exp(lg).sum(); names = ["418", "398", "408"]; X = [-290, 0, 290]
    cam = f.cam((0, Cam(0, -40, 1.16, tilt=50, yaw=-14, roll=-1, cy=60)), (lt, Cam(20, -40, 1.08, tilt=48, yaw=-6, cy=60)), (up, Cam(40, -40, 1.1, tilt=47, yaw=3, cy=70)), (f.dur, Cam(0, -40, 1.02, tilt=49, yaw=10, roll=1, cy=60)))
    with f.sheet(cam):
        f.ink(P_line(-440, 118, 440, 118), INK, 4, f.p(.1, .7))
        for i, x in enumerate(X): f.text(names[i], x, 200, 74, mixc(INK, BLUE, float(i == 2)), "it", p=f.p(.3 + i * .12, .5))
        f.pulse(290, 40, f.cue("right.", 2), 90, 700, 1.3, GREEN)
    H_ = 760; sc = [f.p(.35 + i * .15, .8, overshoot) for i in range(3)]
    for i in (0, 1, 2):
        h = max(2, pr[i] * H_ * sc[i]); hot = i == 2; f.box(cam, X[i] - 74, -30, X[i] + 74, 90, 0, h, BLUE if hot else (128, 146, 190), top=mixc(BLUE if hot else (128, 146, 190), (255, 255, 255), .25))
        x, y, s = cam.pt(X[i], 30, h); x2, y2, _ = cam.pt(X[i], 90, h * .5)
        if sc[i] > .5: f.text(f"{pr[i]:.2f}".lstrip("0") if 0 else f"{pr[i]:.2f}", x2, y2 + 16, 50, WHITE, "it", a=ss(.5, 1, sc[i]) * float(h > 110))
        vis = f.p(up if hot else dn + (i * .12), .5) * (1 - ss(.55, 1, q) * .0); col = ORANGE if hot else RED; L = abs(g[i]) * 270 * vis
        if vis > .02:
            if hot: f.arrow(x, y - 30, x, y - 30 - L, col, 13, 1, 34); f.math("+0.8", x, y - L - 62, 66, col, p=vis)
            else: f.arrow(x, y - 40 - L, x, y - 40, col, 13, 1, 34); f.math(f"-{abs(g[i])}", x, y - 40 - L - 34, 66, col, p=vis)
    tumble(f, cam, 120, 330, 92, lt - .7, 1.2, 420, final=(0, 0, .5), dx=-500)
    if f.t > f.cue("right.", 2): x, y, _ = cam.pt(400, 190, 0); f.tick(x, y - 14, 28, f.p(f.cue("right.", 2), .4), 9)
    f.dof(380, 1430, 4, 5)
    f.text("17 × 24 = ?", W / 2, 330, 104, INK, p=f.p(-.2, .6), a=1 - f.p(f.at(3) - .4, .3))
    T = r"\text{push}\;=\;\class{o}{1}\;-\;\class{p}{\pi}"
    f.math(T, W / 2, 330, 84, INK, p=f.p(f.cue("one,", 3) - .2, .8), cols={"o": ORANGE, "p": BLUE}, a=1 - f.p(dn - .3, .4)); T2 = r"\text{push}\;=\;\class{o}{0}\;-\;\class{p}{\pi}"
    f.math(T2, W / 2, 330, 84, INK, p=f.p(dn - .1, .6), cols={"o": RED, "p": BLUE}, a=1 - f.p(f.at(5) - .2, .4)); f.math(r"\nabla \log \pi \;=\; \class{o}{\mathbf{1}_{a}} - \class{p}{\pi}", W / 2, 330, 84, INK, p=f.p(f.at(5), .8), cols={"o": ORANGE, "p": BLUE})


@shot
def a3_noise(f):
    ws = ["Double", "it", ",", "then", "add", "the", "two", ":", "408", "."]; sizes = 54; sp = 19; w = [text_w("cap", sizes, x) for x in ws]; x0 = 0; pos = []
    for x, ww in zip(ws, w): x0 += (sp if x not in ",.:" else 4); pos.append(x0); x0 += ww
    tot = x0; mid = lambda i: pos[i] + w[i] / 2 - tot / 2; cm = f.cue("comma."); br = f.cue("brilliant"); sh = f.at(3) - .15
    cam = f.cam((0, Cam(-60, 0, 1.12, tilt=16, roll=-3)), (f.at(1) + .8, Cam(0, -20, .98, tilt=14, roll=-1)), (br, Cam(mid(4), -10, 1.25, tilt=12, roll=1)), (cm - .15, Cam(mid(2) + 10, -76, 3.1, tilt=9, roll=2)), (sh - .1, Cam(mid(2) + 10, -78, 3.25, tilt=9, roll=2)), (sh + .8, Cam(0, 1300, 1.0, tilt=10, roll=-1)), (f.dur, Cam(0, 1290, 1.12, tilt=8, roll=1.5)))
    with f.sheet(cam):
        for i, x in enumerate(ws):
            f.text(x, pos[i] - tot / 2, 20, sizes, INK, "cap", "l", p=f.p(.0 + i * .06, .3)); p = f.p(f.at(1) + .35 + i * .07, .5); c = RED if (i == 2 and f.t > cm - .2) else ORANGE
            h = 66 * (x in ',.:'); f.arrow(mid(i), -90, mid(i), -210 - h, c, 8, p, 24); f.math("+1", mid(i) - 17 * (i + 1 < len(ws) and ws[i + 1] in ",.:"), -232 - h, 46, c, p=p)
        if f.t > sh - .5:
            f.dot(0, 1440, 20, INK); k = int((f.t - sh) * 5.5); r = np.random.default_rng(9)
            for j in range(26):
                a = -math.pi / 2 + .25 + r.normal() * .62; L = 380 * (1 + r.normal() * .22)
                if j < k: f.ink(P_line(0, 1440, L * math.cos(a), 1440 + L * math.sin(a)), ORANGE, 3.5, 1, .22 if j < k - 1 else .0, wob=.4)
            jj = max(0, min(k - 1, 25)); r = np.random.default_rng(9)
            for j in range(jj + 1): a = -math.pi / 2 + .25 + r.normal() * .62; L = 380 * (1 + r.normal() * .22)
            wob = .05 * math.sin(f.t * 31); f.arrow(0, 1440, L * math.cos(a + wob), 1440 + L * math.sin(a + wob), ORANGE, 11, f.p(sh, .4), 36); f.text("which way is up?", 0, 1536, 66, INK, p=f.p(sh + .4, .7))
    f.dof(400, 1400, 6, 6)


@shot
def a3_baseline(f):
    r = np.random.default_rng(21); n = 13; R = np.clip(.55 + .23 * r.normal(size=n), .08, .98); R[4], R[9] = .2, .95; b = R.mean(); X = np.linspace(-370, 370, n); Y = lambda v: 160 - 470 * v
    sub_, up, adv, avg, lot = f.cue("subtract"), f.at(1), f.at(2), f.at(3) - .2, f.cue("lot", 4)
    cam = f.cam((0, Cam(-60, -60, 1.14, tilt=14, roll=-3)), (up, Cam(0, -30, 1.05, tilt=10, roll=-1)), (adv - .2, Cam(0, -40, 1.05, tilt=9, roll=0)), (adv + .7, Cam(0, -200, 1.0, tilt=8, roll=1)), (avg - .1, Cam(0, -200, 1.03, tilt=8, roll=1)), (avg + .9, Cam(0, 1230, 1.0, tilt=9, roll=-1)), (f.dur, Cam(0, 1230, 1.1, tilt=7, roll=1)))
    bl = f.p(f.cue("expected") - .4, .8, ease_io)
    with f.sheet(cam):
        f.ink(P_line(-420, Y(0), 420, Y(0)), INK, 4.5, f.p(.0, .6)); f.ink(P_line(-420, Y(0), -420, Y(1.08)), INK, 4.5, f.p(.0, .6)); f.text("score", -400, Y(1.1), 48, ORANGE, align="l", p=f.p(.1, .5)); f.text("answers", 420, Y(0) + 58, 48, INK, align="r", p=f.p(.2, .5))
        yb = lerp(Y(0), Y(b), bl); f.ink(P_line(-420, yb, 430, yb), BLUE, 6, f.p(sub_ - .2, .7), 1, dash=(26, 16), wob=.4); f.text("what you expected", -14, yb - 24, 39, BLUE, p=f.p(f.cue("expected") + .1, .6), halo=1)
        for i in range(n):
            y = Y(R[i]); p = f.p(.15 + i * .04, .35, overshoot); hot = R[i] > b; t0 = f.cue("Better", 1) if hot else f.cue("Worse,", 1); q = f.p(t0 + i * .03, .5); c = mixc(INK, ORANGE if hot else RED, q)
            if q > 0: f.ink(P_line(X[i], yb, X[i], y, 8), c, 7, q, wob=.2, seed=i); d = -1 if hot else 1; f.ink(P_poly([(X[i] - 15, y - d * 34), (X[i], y - d * 12), (X[i] + 15, y - d * 34)], 5), c, 7, ss(.6, 1, q), wob=.1)
            else: f.ink(P_line(X[i], Y(0), X[i], y, 8), (180, 184, 190), 3, p, .7, wob=.2, seed=i)
            f.dot(X[i], y, 16 * p, c)
        for yy in (-520, 800): f.math(r"\class{A}{A}\;=\;\class{R}{R}\;-\;\class{b}{b}", 0, yy, 116, INK, p=f.p(adv + .1, .8), cols={"A": ORANGE, "R": ORANGE, "b": BLUE})
        f.text("the advantage", 0, -650, 96, ORANGE, p=f.on("advantage.", .7, 2))
        if f.t > avg - .3:
            z = f.p(lot - .35, 1.1, ease_io); rr = np.random.default_rng(9); f.dot(0, 1420, 20, INK); k = int((f.t - avg) * 6) + 3
            for j in range(26):
                e = rr.normal(), rr.normal(); a = -math.pi / 2 + .25 + e[0] * lerp(.62, .10, z); L = 380 * (1 + e[1] * lerp(.22, .06, z)); f.ink(P_line(0, 1420, L * math.cos(a), 1420 + L * math.sin(a)), mixc(ORANGE, GREEN, z * .2), 3.5, 1, .25, wob=.4)
                if j == k % 26: hot = (a, L)
            a, L = hot; f.arrow(0, 1420, L * math.cos(a), 1420 + L * math.sin(a), ORANGE, 11, 1, 36); m = -math.pi / 2 + .25; f.ink(P_line(0, 1420, 470 * math.cos(m), 1420 + 470 * math.sin(m)), GREEN, 5, f.p(avg + .3, .6), 1, dash=(22, 14)); f.text("uphill", 470 * math.cos(m) + 120, 1450 + 470 * math.sin(m), 60, GREEN, p=f.p(avg + .6, .5))
    f.dof(330, 1420, 5, 5)
