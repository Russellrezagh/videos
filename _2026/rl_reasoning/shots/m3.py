"""The gradient, in full: the goal, the proof, why a logarithm, the push on one word, the baseline, the critic."""
from shots.mathkit import *

PGS = MA.POLICY_GRADIENT.steps


@shot
def a3_sum(f):
    t1, t2, t3, t4, t5, t6 = [f.at(i) for i in range(1, 7)]; L = Ladder(PGS[:2], -500, 290, 84, width=880)
    cam = f.cam((0, Cam(0, -200, 1.12, tilt=14, roll=-3)), (t1 + .6, Cam(0, -400, 1.1, tilt=10, roll=-1)), (t3, Cam(0, -310, 1.08, tilt=9, roll=0)), (t4, Cam(0, -210, 1.06, tilt=8, roll=1)), (t5 + .5, Cam(0, 20, 1.0, tilt=8, roll=0)), (f.dur, Cam(0, 30, 1.05, tilt=6, roll=-1)))
    with f.sheet(cam):
        fo = {0: {"pi": f.between(f.cue("Only", 2) - .1, t3 + .2)}}
        if f.t > f.cue("scores", 2) and f.t < f.cue("Only", 2): fo = {0: {"R": f.between(f.cue("scores", 2), f.cue("Only", 2))}}
        st = f.p(t4 + .3, .4); L.draw(f, [t1 + .1, f.cue("passes", 3) - .2], focus={**fo, 1: {"S": .9 * f.between(f.cue("sum", 4) - .1, t5 + 1.0)}})
        b = L.box(0, "R"); f.text("no theta here", (b[0] + b[2]) / 2 - 20, b[1] - 40, 42, ORANGE, p=f.on("depend", .6, 2), a=1 - f.p(t3 + .4, .4))
        if f.t > f.cue("sum", 4): b = L.box(1, "S"); frame_box(f, b, RED, f.on("sum", .6, 4), 14); f.text("every possible answer", (b[0] + b[2]) / 2 + 400, b[3] - 6, 44, RED, p=f.on("every", .7, 4))
        if f.t > t5 - .1:      # fifty thousand, to the tenth: the count runs away
            n = clamp((f.t - f.cue("ten", 5)) / 2.6) * 10; k = int(min(10, n)); q = np.random.default_rng(4); f.math(r"50{,}000^{\,%d}" % max(1, k), -210, 300, 92, INK, p=f.p(t5 + .1, .5)); e = k * math.log10(50000)
            f.math(r"\approx\;10^{\,%d}" % round(max(e, 4.7)), 215, 300, 92, RED, p=f.p(f.cue("ten", 5), .4)); f.text("answers of %d word%s" % (max(1, k), "s" if k > 1 else ""), 0, 378, 44, GREY, p=f.p(t5 + .4, .6))
            for i in range(10):
                if i < k: x = -405 + i * 90; f.ink(P_rect(x - 36, 120, x + 36, 180), BLUE, 3.5, f.p(f.cue("ten", 5) + i * .26 - .1, .3), wob=.5, seed=i)
    f.dof(200, 1420, 4, 5)
    drift(f, [c_("J", "J"), r"\class{S}{\sum}", r"\nabla", c_("pi", r"\pi"), c_("R", "R"), c_("g", r"\log"), c_("E", r"\mathbb{E}"), c_("pi", r"\theta"), "y"], t1 + .1, (W / 2, 420), 3, cols={"S": INK})
    big(f, "where does it come from?", 420, -.2, t1 - .3, 88, INK); big(f, "let's prove it", 560, f.cue("prove") - .1, t1 - .3, 112, GREEN)
    big(f, "stuck", 1300, f.cue("stuck.", 4) - .1, t5 - .3, 120, RED)


@shot
def a3_proof(f):
    t = [f.at(i) for i in range(7)]; L = Ladder(PGS[1:], -660, [262, 282, 240], 84, width=900, note_y={3: 1.45}); m1, sl, sw, av = f.cue("multiply", 1) - .1, f.cue("slope", 3) - .1, f.cue("Swap", 4), f.cue("average.", 5) - .7
    cam = f.cam((0, Cam(0, -40, 1.03, tilt=6, roll=-1)), (.7, Cam(-20, -560, 1.16, tilt=9, roll=-1)), (t[2] - .2, Cam(0, -470, 1.12, tilt=9, roll=.5)), (t[2] + .8, Cam(40, -310, 1.24, tilt=8, roll=1)), (t[3] + 1.3, Cam(40, -300, 1.27, tilt=8, roll=1)), (sw + .5, Cam(0, -300, 1.08, tilt=8, roll=0)), (av + 1.2, Cam(0, -120, 1.0, tilt=8, roll=-.5)), (f.dur, Cam(0, -125, 1.05, tilt=6, roll=-1)))
    with f.sheet(cam):
        g = f.between(f.cue("piece.", 2) - .2, t[3] + 1.4); L.draw(f, [-.5, m1, sw - .1, av], hold=(3,), note_a=1 - g)
        b = part_box(PGS[2].tex, "pi", L.x, L.y[1], L.size, anchor="eq", nth=1)
        if g > 0:
            X = [v for v in raw(PGS[2].tex)]; o = off_of(PGS[2].tex, L.x, L.size, anchor="eq"); k = L.size / 1000; bar = max((v for v in X if "h" in v[3] and v[4].width() > 1500), key=lambda v: v[4].width())[4]
            bx = (o + bar.left() * k, L.y[1] - 96, o + bar.right() * k, L.y[1] + 76); frame_box(f, bx, BLUE, f.p(f.cue("piece.", 2) - .3, .7), 10, 4.5, g); f.text("the change", (bx[0] + bx[2]) / 2, bx[1] - 26, 36, BLUE, p=f.on("change,", .5, 2), a=g); f.text("the thing that's changing", (bx[0] + bx[2]) / 2, bx[3] + 46, 36, BLUE, p=f.on("thing", .5, 2), a=g)
        q = f.p(sl, .8) * (1 - f.p(sw + 1.0, .5))
        if q > 0: eq(f, r"\frac{\nabla\pi}{\pi}\;=\;" + c_("g", r"\nabla\log\pi"), 60, L.y[1] + 250, 74, f.p(sl, .8), 1 - f.p(sw - .25, .25), cols={"": INK})
        if f.t > av + .9: f.pulse(0, L.y[3], f.cue("proof.", 6) - .3, 200, 1100, 1.7, GREEN); b = (L.box(3, "E", 0)[0], L.y[3] - 78, L.box(3, "E")[2], L.y[3] + 44); frame_box(f, b, GREEN, f.p(f.cue("proof.", 6) - .3, .9), 18, 6)
        if f.t > av + .9: b = L.box(3, "E"); sq = f.p(f.cue("proof.", 6) + .1, .35); f.fill(P_rect(b[2] + 48, L.y[3] + 2, b[2] + 48 + 38 * sq + .1, L.y[3] + 40), INK, sq)
    f.dof(200, 1420, 4, 5)
    big(f, "nothing has changed", 1330, f.cue("Nothing", 1) - .1, t[2] - .3, 76, GREEN)


@shot
def a3_logwhy(f):
    t = [f.at(i) for i in range(6)]; nine, other = f.cue("nine", 1), f.cue("other,", 1); dv = f.cue("divide", 3) - .1; rare = f.cue("rare", 4); last = t[5] - .15
    cam = f.cam((0, Cam(0, -60, 1.1, tilt=40, yaw=-10, roll=-1, cy=40)), (t[2], Cam(0, -60, 1.02, tilt=42, yaw=-4, cy=40)), (t[4] + 1, Cam(0, -60, 1.05, tilt=40, yaw=5, cy=40)), (last - .1, Cam(0, -60, 1.05, tilt=40, yaw=6, cy=40)), (last + .8, Cam(0, 1160, 1.0, tilt=8, yaw=0)), (f.dur, Cam(0, 1150, 1.06, tilt=6)))
    u = f.p(dv, 1.3, ease_io); pushes = [lerp(1, 1 / .9, u), lerp(1, 10, u)]; U = 46; X = (-230, 230)
    n1 = [f.p(nine + .15 + i * .16, .35) for i in range(9)]; n2 = f.p(other + .2, .4); pl = f.p(t[2] + .2, .8)
    with f.sheet(cam):
        f.ink(P_line(-430, 110, 430, 110), INK, 4, f.p(.1, .6))
        for i, s in enumerate(("answer A", "answer B")): f.text(s, X[i], 186, 54, INK, p=f.p(.3 + .2 * i, .5)); f.text(("odds  0.9", "odds  0.1")[i], X[i], 250, 46, BLUE, p=f.p((nine, other)[i], .5))
    tops = []
    for j, (x, n) in enumerate(zip(X, (n1, [n2]))):
        z = 0
        for i, q in enumerate(n):
            if q <= 0: continue
            h = U * pushes[j] * q; fall = 260 * (1 - q) ** 2; f.box(cam, x - 92, -40, x + 92, 80, z + fall, z + fall + h - 4, BLUE, min(1, q * 2), top=mixc(BLUE, (255, 255, 255), .3), shadow=.25 if i == 0 else 0); z += h
        tops.append(z)
    f.dof(330, 1430, 4, 5)
    if f.t < last + .5:
        o = 1 - f.p(last - .1, .4)
        for j, x in enumerate(X):
            if tops[j] > 8: px, py, _ = cam.pt(x, -40, tops[j]); s = f"{lerp((9, 1)[j], 10, u):.0f}" if j == 0 else f"{lerp(1, 10, u):.0f}"; f.text("total push " + (str(round(sum(n1))) if j == 0 and u == 0 else s), px, py - 34, 50, ORANGE if u > .9 else INK, a=o * ss(.2, .8, pl + .4 * (f.t > other)))
        big(f, "equally good?", 360, f.p(0, 1) * 0 + t[1] - .2, t[2] - .2, 88, INK); big(f, "wins by being common", 360, f.cue("wins", 2) - .2, t[3] - .2, 88, RED)
        eq(f, r"\text{push}\;\times\;\frac{1}{" + c_("pi", r"\pi") + "}", W / 2, 370, 88, f.p(dv, .8), 1 - ss(t[4] - .1, t[4] + .2, f.t)); big(f, "one push, nine times as strong", 360, rare - .1, last - .2, 68, BLUE); big(f, "fair", 470, f.cue("fair.", 4) - .2, last - .2, 120, GREEN)
    if f.t > last - .2:
        with f.sheet(cam):
            eq(f, c_("g", r"\nabla\log\pi") + r"\;=\;\frac{\nabla\pi}{" + c_("pi", r"\pi") + "}", 0, 700, 100, f.p(last + .25, .9)); A = Axes(-330, 1440, 690, 500, (0, 1), (-3.3, .2)); A.frame(f, f.p(last + .2, .7), "odds", "log of the odds", xcol=BLUE); lg = lambda x: np.log(np.maximum(x, 1e-3)); A.plot(f, lg, BLUE, 8, f.p(last + .5, 1.1), xr=(.037, 1))
            for v, d in ((.1, 1.2), (.9, 1.7)):
                q = f.p(last + d, .5); x, y = A.pt(v, np.log(v)); dx = 1.0; r = math.atan2(-(1 / v) * A.h / 3.5, A.w); ln = 105
                f.ink(P_line(x - ln * math.cos(r), y - ln * math.sin(r), x + ln * math.cos(r), y + ln * math.sin(r)), ORANGE, 7, q); f.dot(x, y, 14 * q, ORANGE); f.text(("steep: 1/0.1" if v < .5 else "gentle: 1/0.9"), x + (48 if v < .5 else -30), y + (30 if v < .5 else 76), 44, ORANGE, align="l" if v < .5 else "c", p=q)


NAMES3, X3 = ("418", "398", "408"), (-290, 0, 290); PALE = (128, 146, 190)
GOAL = c_("J", r"J(\theta)") + r"\;" + c_("eq", "=") + r"\;" + c_("S", r"\sum_y") + r"\," + c_("pi", r"\pi_\theta(y)") + r"\;" + c_("R", "R(y)")


@shot
def a3_goal(f):
    t = [f.at(i) for i in range(7)]; w, add, num, mv, up = f.cue("Weigh", 2), f.cue("Add", 3), t[4], t[5], f.cue("Make", 6)
    q = f.p(mv + .2, max(.8, up - mv - .6), ease_io); P = np.array([.5, .3, .2]) * (1 - q) + np.array([.08, .07, .85]) * q; J = P[2]; HT = 560
    cam = f.cam((0, Cam(0, -20, 1.06, tilt=50, yaw=-13, roll=-1, cy=120)), (t[2], Cam(0, -20, 1.0, tilt=48, yaw=-5, cy=120)), (t[4], Cam(0, 0, 1.02, tilt=47, yaw=2, cy=120)), (f.dur, Cam(0, 0, 1.02, tilt=49, yaw=11, roll=1, cy=120)))
    with f.sheet(cam):
        f.ink(P_line(-440, 118, 440, 118), INK, 4, f.p(t[1] - .2, .7))
        for i, x in enumerate(X3):
            f.text(NAMES3[i], x, 200, 74, INK, p=f.p(t[1] + i * .15, .5)); r = f.p(w + .1 + i * .12, .5, overshoot)
            if r > .02: f.dot(x, 272, 42 * r, ORANGE if i == 2 else (190, 192, 196)); f.math("01"[i == 2], x, 290, 50, WHITE, a=clamp(r))
    sc = [f.p(t[1] + .1 + i * .15, .8, overshoot) for i in range(3)]; columns(f, cam, X3, [max(1, P[i] * HT * sc[i] + (64 + 48 * math.sin(f.t * 2.6 + i * 1.5)) * f.p(-.1, .6) * (1 - clamp(sc[i]))) for i in range(3)], [BLUE if i == 2 else PALE for i in range(3)])
    for i, x in enumerate(X3):
        if sc[i] > .6: px, py, _ = cam.pt(x, -30, P[i] * HT); f.text(f"{P[i]:.2f}", px, py - 22, 52, BLUE, a=ss(.6, 1, sc[i]))
    f.dof(430, 1440, 4, 5)
    fo = {"J": f.between(up - .1, f.dur + 1)} if f.t > up - .1 else {"pi": f.between(f.cue("likely", 2) - .3, add)}
    eq(f, GOAL, W / 2, 350, 104, parts={"S": f.p(f.cue("every", 1) - .2, .5), "R": f.p(f.cue("score", 2) - .2, .5), "pi": f.p(f.cue("likely", 2) - .3, .7), "eq": f.p(add, .4), "J": f.p(add, .6)}, focus=fo if max(fo.values()) > 0 else None)
    big(f, "the height, as one line", 350, -.2, t[1] - .3, 92, INK); big(f, "the expected reward", 560, f.cue("expected", 3) - .1, num - .2, 76, ORANGE)
    if f.t > num - .1:
        x0 = W / 2; a = f.p(num, .7); s = [f"{v:.2f}" for v in P]
        f.math(rf"{s[0]}\cdot 0\;+\;{s[1]}\cdot 0\;+\;{s[2]}\cdot 1\;=\;\class{{R}}{{{J:.2f}}}", x0, 560, 60, INK, p=a, cols={"R": ORANGE}); u = f.p(up, .6)
        if u > 0: b = part_box(GOAL, "J", W / 2, 350, 104); f.arrow(b[0] - 42, 372, b[0] - 42, 372 - 120 * u, ORANGE, 12, 1, 34)


LS = c_("pi", r"\log\pi_a") + r"\;=\;" + c_("z", "z_a") + r"\;" + c_("minus", "-") + r"\;" + c_("Z", r"\log\sum_j e^{\,z_j}")
DS = r"\frac{\partial\log\pi_a}{\partial z_j}\;=\;" + c_("o", r"\mathbf{1}_{[j=a]}") + r"\;" + c_("minus", "-") + r"\;" + c_("pi", r"\pi_j")


@shot
def a3_slope(f):
    t = [f.at(i) for i in range(6)]; sp, mn, nd, one, oth, sec, end = f.cue("splits", 1), f.cue("minus", 1), f.cue("Nudge", 2), f.cue("first", 3), f.cue("Otherwise,", 3), f.cue("second", 4), f.cue("one,", 5) - .2; K = {"o": ORANGE, "minus": INK}
    cam = f.cam((0, Cam(0, -260, 1.16, tilt=16, roll=-3)), (t[1], Cam(0, -260, 1.08, tilt=12, roll=-1)), (t[2], Cam(0, -230, 1.05, tilt=9, roll=0)), (one, Cam(-50, -130, 1.1, tilt=8, roll=1)), (sec + .3, Cam(40, -130, 1.1, tilt=8, roll=-1)), (end, Cam(0, -25, 1.0, tilt=8, roll=0)), (f.dur, Cam(0, -20, 1.03, tilt=6, roll=1)))
    zs = MA.Z0.copy(); wig = f.between(nd, sec) * math.sin((f.t - nd) * 4.2) * .22; zs[1] += wig; pr = MA.softmax(zs)
    with f.sheet(cam):
        g = 1 - f.p(t[1] - .2, .5) * .0; yy = lerp(-420, -690, f.p(t[1] - .3, .9, ease_io))
        for i in range(3):                              # three raw scores on rails, the middle one gets nudged
            y = yy + i * lerp(150, 84, f.p(t[1] - .3, .9, ease_io)); p = f.p(.0 + .12 * i, .6); hot = i == 1 and nd < f.t < sec + 1; f.text(NAMES3[i], -400, y + 18, 54, BLUE if i == 2 else INK, align="l", p=p); f.ink(P_line(-240, y, 330, y), (170, 174, 184), 3, p, wob=.3); x = -240 + 570 * (zs[i] + .6) / 2.2
            f.dot(x, y, 19 * p, ORANGE if hot else BLUE); f.text(f"{zs[i]:.1f}" if not hot else f"{zs[i]:.2f}", 440, y + 18, 50, ORANGE if hot else BLUE, align="r", p=p)
        eq(f, LS, 0, -250, 86, parts={"pi": f.p(t[1], .6), "": f.p(t[1] + .2, .5), "z": f.p(f.cue("score", 1) - .1, .5), "minus": f.p(mn - .1, .3), "Z": f.p(f.cue("log", 1, 1) - .2, .8)}, cols=K, focus={"z": f.between(one - .1, sec - .1)} if f.t < sec - .1 else {"Z": f.between(sec - .1, end - .1)})
        bz, bZ = part_box(LS, "z", 0, -250, 86), part_box(LS, "Z", 0, -250, 86); xa, xb = (bz[0] + bz[2]) / 2 - 90, (bZ[0] + bZ[2]) / 2
        if f.t > one - .2:
            a = 1 - f.p(end, .5) * .65; f.arrow((bz[0] + bz[2]) / 2, -215, xa, -90, ORANGE, 4, f.p(one - .1, .5), 16, a); f.math("1", xa, 10, 104, ORANGE, p=f.p(f.cue("one,", 3) - .2, .4), a=a); f.text("if it picked this word", xa, 66, 38, ORANGE, p=f.on("picked.", .5, 3, lead=.5), a=a); f.math("0", xa, 160, 78, GREY, p=f.p(oth, .4), a=a); f.text("if it didn't", xa, 210, 36, GREY, p=f.p(oth + .2, .5), a=a)
        if f.t > sec - .2:
            a = 1 - f.p(end, .5) * .65; f.arrow(xb + 60, -195, xb + 40, -62, BLUE, 4, f.p(sec, .5), 16, a); q = f.p(sec + .35, .8); morph(f, r"\frac{e^{\,z_j}}{\sum_k e^{\,z_k}}", r"\frac{e^{\,z_j}}{\sum_k e^{\,z_k}}\;=\;" + c_("pi", r"\pi_j"), clamp((f.t - f.cue("odds.", 4) + .3) / .6), xb - 40, 56, 66, xb - 40, 56, 66, a) if q >= 1 else f.math(r"\frac{e^{\,z_j}}{\sum_k e^{\,z_k}}", xb - 40, 56, 66, INK, p=q, a=a); f.text("that word's odds", xb - 40, 170, 40, BLUE, p=f.on("odds.", .5, 4), a=a)
        if f.t > end - .6:
            eq(f, DS, 0, 330, 78, f.p(end - .5, 1.0), cols=K); e = extent(DS, fit(DS, 78)); b = (-(e[1] - e[0]) / 2, 238, (e[1] - e[0]) / 2, 392); frame_box(f, b, BLUE, f.p(end + .7, .8), 18, 5)
    f.dof(200, 1440, 4, 5)


@shot
def a3_copy(f):
    t = [f.at(i) for i in range(5)]; cam = f.cam((0, Cam(0, -230, 1.14, tilt=15, roll=-3)), (t[1], Cam(0, -330, 1.1, tilt=11, roll=-1)), (t[2] - .1, Cam(0, -330, 1.12, tilt=10, roll=0)), (t[2] + .8, Cam(0, -40, 1.05, tilt=9, roll=1)), (t[3] + .6, Cam(0, -70, 1.0, tilt=8, roll=0)), (f.dur, Cam(0, -70, 1.04, tilt=6, roll=-1)))
    one, pre = f.cue("one.", 3), f.cue("pretends", 3)
    F1 = r"\nabla_\theta\log\,\class{pi}{\pi_\theta}(\,\class{who}{\text{their word}}\,)\;\times\;\class{psi}{1}"; F2 = r"\nabla_\theta\log\,\class{pi}{\pi_\theta}(\,\class{who}{\text{its own word}}\,)\;\times\;\class{psi}{R}"
    with f.sheet(cam):
        for k, (y, ws, title, tt, col) in enumerate(((-560, ("the", "cat", "pulled", "the", "loop"), "copying", t[1], INK), (60, ("the", "cat", "chewed", "the", "string"), "reinforcement", t[2], BLUE))):
            if f.t < tt - .3: continue
            f.text(title, -430, y - 130, 62, RED if k == 0 else BLUE, align="l", p=f.p(tt - .1, .6)); p = [f.p(tt + .2 + i * .14, .35) for i in range(5)]; X = words(f, ws, 0, y + 60, 56, p, col, 26)
            f.text(("a person wrote this", "the model wrote this")[k], 430, y - 130, 40, GREY, align="r", p=f.p(tt + .5, .6))
            for i, x in enumerate(X):
                q = f.p(f.cue(("pushes", "pushes")[k], k + 1) + i * .08, .45); r = 1 if k == 0 else .55; c = ORANGE; f.arrow(x, y + 2, x, y + 2 - 74 * (1 if k == 0 else 1), c, 7, q, 20)
            eq(f, (F1, F2)[k], 0, y + 170, 58, f.p(f.cue("log", 1) - .5 if k == 0 else f.cue("score.", 2) - 1.0, .9), cols={"who": RED if k == 0 else BLUE}, focus={"psi": f.between(pre, f.dur + 2)} if f.t > pre else None, low=.45)
            b = part_box((F1, F2)[k], "psi", 0, y + 170, 58); frame_box(f, b, ORANGE, f.p(one - .25 + k * .2, .5), 20, 5)
        if f.t > t[3]: f.pulse((part_box(F1, "psi", 0, -390, 58)[0]), -410, one, 40, 600, 1.3, ORANGE)
    f.dof(200, 1440, 4, 5)
    drift(f, ["~the", "~cat", "~pulled", "~the", r"\class{A}{\uparrow}", "~loop", r"\class{A}{\uparrow}"], t[1], (W / 2, 560), 6, (830, 1260), cols={"~the": INK, "~cat": INK, "~pulled": INK, "~loop": BLUE})
    big(f, "you've met this", 560, .0, t[1] - .25, 110, INK); big(f, "push before", 690, .35, t[1] - .25, 110, ORANGE)


@shot
def a3_zero(f):
    t = [f.at(i) for i in range(7)]; ST = MA.BASELINE.steps; L = Ladder(ST, -690, [205, 245, 212, 178], 78, width=860, note=34, note_y={0: 1.05, 3: 1.62}); bk, pl, one, none = f.cue("backwards,", 2) - .3, f.cue("Pull", 3), f.cue("one.", 4) - .25, f.cue("no", 5) - .1
    cam = f.cam((0, Cam(0, -330, 1.18, tilt=14, roll=-3)), (t[1] + .5, Cam(0, -480, 1.16, tilt=11, roll=-1)), (bk + .8, Cam(0, -420, 1.1, tilt=9, roll=0)), (pl + .6, Cam(0, -230, 1.06, tilt=8, roll=1)), (none + .5, Cam(0, -110, 1.0, tilt=8, roll=0)), (f.dur, Cam(0, -110, 1.04, tilt=6, roll=-1)))
    with f.sheet(cam):
        L.draw(f, [t[1] - .1, bk, f.cue("cancel.", 2) - .25, pl, none], hold=(4,), old=0)
        if f.t > bk + 1.2:
            b = part_box(ST[1].tex, "pi", L.x, L.y[1], L.size, anchor="eq", nth=0); k = f.p(f.cue("cancel.", 2) - .5, .4); f.strike(b[0] - 6, b[3] + 4, b[2] + 6, b[1] - 2, k, 5); b = part_box(ST[1].tex, "pi", L.x, L.y[1], L.size, anchor="eq", nth=2); f.strike(b[0] - 6, b[3] + 4, b[2] + 6, b[1] - 2, f.p(f.cue("cancel.", 2) - .3, .4), 5)
        if f.t > none + .8: b = L.box(4, "one", 1); f.pulse((b[0] + b[2]) / 2, b[1] + 20, f.cue("nothing", 5), 40, 800, 1.5, GREEN); f.ink(P_arc((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 58), GREEN, 7, f.p(f.cue("nothing", 5) - .1, .6))
        if f.t > f.cue("added", 3) - .4:               # the odds trade places, the total never moves
            a = f.p(f.cue("added", 3) - .3, .5); z = np.array([math.sin(f.t * 1.3), math.sin(f.t * 1.7 + 2), math.sin(f.t * 1.1 + 4)]) * .8; pr = MA.softmax(z); x = -400; y = 262
            for i, v in enumerate(pr): f.fill(P_rect(x + 3, y - 40, x + 800 * v - 3, y + 22), (BLUE, (96, 130, 222), (160, 180, 232))[i], a); f.text(f"{v:.2f}", x + 400 * v, y + 8, 42, WHITE, a=a * ss(.08, .14, v)); x += 800 * v
            f.ink(P_poly([(-400, y - 66), (-400, y - 56), (400, y - 56), (400, y - 66)], 10), GREEN, 4, f.p(one, .7)); f.text("always 1", 290, y - 78, 48, GREEN, p=f.p(one + .1, .5), halo=1)
    f.dof(200, 1440, 4, 5)
    drift(f, [c_("R", "R"), "-\\," + c_("b", "b"), c_("E", r"\mathbb{E}"), c_("g", r"\nabla\log") + c_("pi", r"\pi"), "-\\," + c_("b", "b"), r"\class{S}{\sum}"], t[1] - .35, (W / 2, 400), 9, cols={"S": INK})
    big(f, "is that allowed?", 420, f.cue("allowed") - .2, t[1] - .25, 112, RED)


S3 = math.sqrt(3) / 2; CORNER = np.array([(-470, 330), (470, 330), (0, 330 - 940 * S3)])


@lru_cache(1)
def runs():
    """Real REINFORCE, one roll of the dice per step, on three answers worth 3.0, 3.3 and 4.0. Same seeds with and without the baseline."""
    R = np.array([3.0, 3.3, 4.0]); out = []
    for base in (False, True):
        paths = []
        for s in range(14):
            r = np.random.default_rng(100 + s); z = np.array([.75, .35, 0.]); b = MA.softmax(z) @ R; P = [MA.softmax(z)]
            for _ in range(420):
                p = MA.softmax(z); a = r.choice(3, p=p); g = -p; g[a] += 1; z = z + .35 * (R[a] - (b if base else 0)) * g; b += .1 * (R[a] - b); P.append(MA.softmax(z))
            paths.append(np.array(P))
        out.append(paths)
    return out


@shot
def a3_simplex(f):
    t = [f.at(i) for i in range(6)]; cam = f.cam((0, Cam(0, -40, .84, tilt=58, yaw=-26, cy=-70)), (t[1], Cam(0, -60, .9, tilt=46, yaw=-11, cy=-90)), (t[2] + .5, Cam(0, -60, .92, tilt=34, yaw=-4, cy=-90)), (t[4], Cam(0, -60, .92, tilt=30, yaw=4, cy=-90)), (f.dur, Cam(0, -60, .94, tilt=36, yaw=11, cy=-90)))
    to = lambda p: np.asarray(p) @ CORNER; R = np.array([3.0, 3.3, 4.0]); A, B = runs(); sec = f.cue("Subtract", 5) - .1; out = f.p(sec - .1, .5)
    with f.sheet(cam):
        f.fill(CORNER, (70, 105, 210), .20 * f.p(-.2, 1.0)); f.ink(P_poly(CORNER, 30, True), L_BLUE, 5, f.p(-.3, 1.3), .9, wob=.3)
        for k in range(1, 10):
            for e in range(3): u, v, w = np.eye(3)[e], np.eye(3)[(e + 1) % 3], np.eye(3)[(e + 2) % 3]; f.ink(P_line(*to(u * k / 10 + v * (1 - k / 10)), *to(u * k / 10 + w * (1 - k / 10))), L_BLUE, 1.6, f.p(.3 + k * .05, .8), .22, wob=.1)
        g = f.p(t[2] - .1, .6)
        if g > 0:                                       # the exact gradient flow of the average reward under softmax
            n = 11
            for i in range(n + 1):
                for j in range(n + 1 - i):
                    p = (np.array([i, j, n - i - j]) + .33) / (n + 1); dz = p * (R - p @ R); d = p * dz - p * (p @ dz); D = to(p + d) - to(p); m = math.hypot(*D); q = f.p(t[2] + .1 + (i + j) * .05, .5)
                    if m > 1e-6 and q > 0: x, y = to(p); L = (16 + 300 * m ** .8 / 28) * q; L = min(L, 52) * q; ux, uy = D / m; pulse = .5 + .5 * math.sin(f.t * 3 - (p[2]) * 9); al = (.42 + .4 * pulse) * lerp(1, .42, f.p(t[3], .6)); f.arrow(x - ux * L / 2, y - uy * L / 2, x + ux * L / 2, y + uy * L / 2, L_ORANGE, 3.6, 1, 13, al)
        for k, (paths, t0, c, o) in enumerate(((A, t[3] + .5, L_RED, 1 - out), (B, sec + .5, L_GREEN, 1))):
            if f.t < t0 or o <= 0: continue
            span = (t[4] + 2.6 - t0) if k == 0 else 3.0; n = int(clamp((f.t - t0) / span) ** 1.6 * 420) + 2
            for P in paths:
                q = to(P[:n]); w = P[min(n, 420) - 1]; bad = k == 0 and w[2] < .5 and n > 300; f.ink(q[:: max(1, n // 160)], c, 3, 1, .5 * o, wob=0, taper=False); f.dot(q[-1][0], q[-1][1], 13, c, o)
    for i, s in enumerate(("always “418”", "always “398”", "always “408”")):
        x, y, _ = cam.pt(*CORNER[i]); f.text(s, clamp(x, 190, W - 190), y + (66 if i < 2 else -40), 50, L_GREEN if i == 2 else WHITE, p=f.p(f.cue("certain.", 1) - .5 + i * .15, .5))
    if f.t < t[2]: x, y, _ = cam.pt(0, 330 - 940 * S3 / 3); q = f.on("middle,", .5, 1); f.dot(x, y, 12 * q, WHITE); f.text("no idea", x, y - 34, 50, WHITE, p=q)
    f.dof(330, 1440, 3, 4)
    big(f, "every policy there is", 330, .1, t[2] - .2, 88, WHITE); big(f, "the true gradient", 330, f.cue("true", 2) - .1, t[3] - .2, 88, L_ORANGE); big(f, "no baseline", 330, f.cue("Without", 4) - .1, sec - .2, 88, L_RED)
    nb = sum(P[-1][2] < .5 for P in A); ng = sum(P[-1][2] > .5 for P in B); big(f, f"{nb} of {len(A)} end up wrong", 420, f.cue("wrong.", 4) - .4, sec - .2, 60, L_RED); big(f, "with a baseline", 330, sec + .1, 1e9, 88, L_GREEN); big(f, f"{ng} of {len(B)} get home", 420, f.cue("home.", 5) - .5, 1e9, 60, L_GREEN)


DELTA = c_("d", r"\delta_t") + r"\;=\;r_t\;+\;\gamma\," + c_("V", r"V(s_{t+1})") + r"\;-\;" + c_("V2", r"V(s_t)")


@shot
def a3_value(f):
    t = [f.at(i) for i in range(6)]; V, WS = MA.VALUE, MA.ANSWER; n = len(WS); DX = 190; far = f.p(f.cue("jump", 4) + .1, 1.0); HV = lerp(620, 1250, far); A = Axes(-130, 0, DX * (n + .6), HV, (-.1, n + .5), (0, 1.05)); cr, go, slip, jmp, fin = f.cue("second", 1), t[3] - .2, f.cue("slip,", 3), f.cue("jump", 4), t[5]
    k = 5.4 * f.p(go, max(.5, slip - go), ease_io) + 1.9 * f.p(slip - .1, .9, ease_io) + 3.7 * f.p(slip + 1.5, max(.5, jmp - slip - 1.7), ease_io); k = max(k, 1e-3); hx = float(A.pt(k, 0)[0])
    cam = f.cam((0, Cam(-40, -260, 1.1, tilt=16, roll=-3)), (t[1], Cam(160, -250, 1.02, tilt=12, roll=-1)), (go, Cam(190, -240, 1.1, tilt=10, roll=0)), (slip, Cam(float(A.pt(4.6, 0)[0]), -260, 1.1, tilt=9, roll=1)), (slip + 1.4, Cam(float(A.pt(6.2, 0)[0]), -210, 1.1, tilt=9, roll=1)), (jmp, Cam(float(A.pt(9, 0)[0]), -250, 1.02, tilt=9, roll=-1)), (jmp + 1.2, Cam(float(A.pt(5.4, 0)[0]), -290, .4, tilt=8, roll=0)), (fin, Cam(float(A.pt(5.4, 0)[0]), -290, .405, tilt=7, roll=0)), (f.dur, Cam(float(A.pt(5.45, 0)[0]), -290, .42, tilt=6, roll=-1)))
    xs = np.arange(n + 1); lw = lerp(1, 1.9, far)
    with f.sheet(cam):
        A.frame(f, f.p(cr - .3, 1.0), "", "how likely to end right?", ycol=GREEN, size=lerp(44, 74, far)); f.ink(P_line(A.x0, A.pt(0, 1)[1], A.x0 + A.w, A.pt(0, 1)[1]), GREEN, 2.5, f.p(cr, 1.0), .5, dash=(14, 12)); f.ink(P_line(A.x0, A.pt(0, .5)[1], A.x0 + A.w, A.pt(0, .5)[1]), GREY, 2, f.p(cr, 1.0), .4, dash=(8, 14))
        for i, w in enumerate(WS):
            x = float(A.pt(i + 1, 0)[0]); p = f.p(.1 + i * .07, .4); c = INK if k < i + .6 else (RED if i in (5, 6) else BLUE); f.text(w, x, lerp(72, 118, far) + 84 * far * (i % 2), lerp(44, 82, far), c, "cap", p=p)
        m = int(k); pts = [A.pt(i, V[i]) for i in range(m + 1)]
        if k > m and m < n: pts.append(A.pt(k, lerp(V[m], V[m + 1], k - m)))
        pts = np.array([(float(a), float(b)) for a, b in pts]); show = f.p(f.cue("guess", 1) - .1, .4)
        if show > 0:
            if len(pts) > 1: f.ink(P_poly(pts, 12), GREEN, 8 * lw, 1, show, wob=.3, taper=False)
            for i in range(m + 1): f.dot(*pts[i], 13 * lw * show, GREEN)
            hxy = pts[-1]; f.dot(*hxy, 19 * lw * show, GREEN); f.text(f"V = {np.interp(k, xs, V):.2f}", hxy[0] + 8, hxy[1] - 40 * lw, 54, GREEN, p=show, a=1 - far, halo=1)
        for i in range(n):                              # each jump becomes an arrow with its own number
            q = f.p(jmp + .2 + i * .09, .5); d = V[i + 1] - V[i]
            if q > 0: x = float(A.pt(i + 1, 0)[0]); y0, y1 = float(A.pt(0, V[i])[1]), float(A.pt(0, V[i + 1])[1]); c = ORANGE if d > 0 else RED; y1 = y1 if abs(y1 - y0) > 26 else y0 - 26 * (1 if d > 0 else -1); f.ink(P_line(x - DX, y0, x, y0), GREY, 3, q, .6, dash=(10, 10), wob=.1); f.arrow(x, y0, x, y1, c, 12, q, 34); f.text(f"{d:+.2f}".replace("-", "−"), x + 20, max(y0, y1) + 88, 80, c, p=q, halo=1)
        if f.t > fin - .1:
            for i, w in ((8, "brilliant"), (3, "comma")): x = float(A.pt(i + 1, 0)[0]); f.ink(P_rect(x - 110, -float(HV * V[i + 1] / 1.05) - 70, x + 130, 240), ORANGE if i == 8 else GREY, 7, f.on(w, .6, 5), wob=1.2, seed=i)
    f.dof(330, 1440, 4, 5)
    big(f, "inside one answer?", 380, f.cue("inside") - .2, t[1] - .25, 100, ORANGE); big(f, "the critic", 340, f.cue("critic.", 2) - .1, go - .2, 110, GREEN)
    eq(f, DELTA, W / 2, 360, 82, f.p(f.cue("called", 4) - .5, 1.0), cols={"V2": GREEN}); big(f, "where it is now, minus where it was", 452, f.cue("TD", 4), 1e9, 46, GREY); big(f, "TD error", 1250, f.cue("TD", 4) - .1, fin - .1, 84, ORANGE)


@shot
def a3_gae(f):
    t = [f.at(i) for i in range(7)]; V = MA.VALUE; D = np.diff(np.r_[V, 1.0]); n = 9; D = D[3:]; n = len(D); allj, mid, left, blend, lam, zero, one, mp = f.cue("every", 2), f.cue("cancel.", 2), t[3], f.cue("blend", 4), f.cue("lambda.", 4), f.cue("Zero", 5), f.cue("One", 5), f.cue("Most", 5)
    L = 0.0
    if f.t > allj - .2: L = f.p(allj - .1, 1.2, ease_io)
    if f.t > blend: L = lerp(1, .6, f.p(blend, .9, ease_io))
    if f.t > zero - .2: L = lerp(.6, 0, f.p(zero - .2, .7, ease_io))
    if f.t > one - .2: L = lerp(0, 1, f.p(one - .2, .7, ease_io))
    if f.t > mp: L = lerp(1, .95, f.p(mp, .8, ease_io))
    w = np.array([L ** k if k else 1.0 for k in range(n)]); X = np.linspace(-400, 400, n); base = -130; K = 680
    cam = f.cam((0, Cam(-120, -100, 1.16, tilt=15, roll=-3)), (t[1] + .6, Cam(-160, -100, 1.14, tilt=12, roll=-1)), (allj, Cam(0, -60, 1.02, tilt=10, roll=0)), (left, Cam(0, 0, 1.0, tilt=9, roll=1)), (blend + .5, Cam(0, -20, 1.0, tilt=10, roll=0)), (f.dur, Cam(0, -10, 1.04, tilt=8, roll=-1)))
    with f.sheet(cam):
        f.ink(P_line(-460, base, 460, base), INK, 4, f.p(-.2, .7))
        for i, x in enumerate(X):
            p = f.p(.0 + i * .07, .4); c = ORANGE if D[i] > 0 else RED; h = max(abs(D[i]), .02) * K * (1 if D[i] > 0 else -1) * p; on = lerp(1, w[i], f.p(t[1] - .1, .8, ease_io))
            f.fill(P_rect(x - 32, base - h, x + 32, base), c, .18); f.fill(P_rect(x - 32, base - h * on, x + 32, base), c, 1); f.math(r"\delta_{t%s}" % (f"+{i}" if i else ""), x, base + (54 if h > 0 else 54 - h), 40, c, a=p * lerp(.35, 1, on))
    f.dof(330, 1440, 4, 5)
    TEL = [r"A_t\;=\;" + c_("d", r"\delta_t"), r"A_t\;=\;" + c_("d", r"\delta_t") + "+" + c_("d1", r"\delta_{t+1}") + "+" + c_("d2", r"\delta_{t+2}") + r"+\cdots"]
    EXP = r"(\class{k1}{V_1}-V_0)+(\class{k2}{V_2}-\class{k1}{V_1})+(R-\class{k2}{V_2})"; END = r"A_t\;=\;" + c_("R", "R") + r"\;-\;V_0"; GA = r"\class{A}{\hat A_t}\;=\;\class{S}{\sum_{k}}\;(\gamma\class{lam}{\lambda})^{k}\;\class{d}{\delta_{t+k}}"; BL = r"\class{A}{\hat A_t}\;=\;\class{d}{\delta_t}+\gamma\class{lam}{\lambda}\,\class{d}{\delta_{t+1}}+(\gamma\class{lam}{\lambda})^2\class{d}{\delta_{t+2}}+\cdots"; K2 = {"d1": ORANGE, "d2": ORANGE, "k1": BLUE, "k2": BLUE}
    flow(f, [(t[1] - .1, TEL[0]), (allj - .1, TEL[1]), (f.cue("all", 2) - .2, EXP, W / 2, 360, 66), (f.cue("real", 3) - .5, END, W / 2, 360, 110), (blend, BL, W / 2, 360, 64), (t[6] - .2, GA, W / 2, 370, 96)], W / 2, 360, 92, cols=K2)
    if mid - .6 < f.t < f.cue("real", 3) - .4:
        for k, c in (("k1", 0), ("k2", .25)):
            for nn in (0, 1): b = part_box(EXP, k, W / 2, 360, 66, nth=nn); f.strike(b[0] - 6, b[3] + 8, b[2] + 6, b[1] - 8, f.p(mid - .4 + c, .35), 6)
    big(f, "how far do you trust it?", 380, f.cue("How") - .1, t[1] - .25, 84, RED); big(f, "steady, but it believes the critic", 480, f.cue("steady.", 1) - .2, allj - .3, 54, GREEN); big(f, "the real result, minus the first guess", 480, f.cue("real", 3) + .1, blend - .2, 54, ORANGE)
    if f.t > blend: rail(f, 210, 870, 1275, L, f.p(blend + .3, .6), BLUE, "0: trust the critic", "1: trust the dice", rf"\lambda = {L:.2f}")
    big(f, "generalised advantage estimation", 560, f.cue("generalised", 6) - .1, 1e9, 60, ORANGE)
